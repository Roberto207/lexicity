"""Comando `lexicity`: as etapas de terminal separadas da Fase 1 (baixar, ingerir, consultar, medir).
Existe porque a convenção dos projetos de estudo exige cada etapa acionável sozinha, sobre a mesma lógica do Streamlit."""
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

from lexicity import generate, ingest, queries

REPORT = Path(__file__).resolve().parent.parent / "eval" / "fase1_cobertura.md"


def driver():
    """Conexão com o Neo4j do docker-compose, com URI e senha lidas do .env."""
    load_dotenv()
    uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    return GraphDatabase.driver(uri, auth=("neo4j", os.environ["NEO4J_PASSWORD"]))


def main() -> None:
    parser = argparse.ArgumentParser(prog="lexicity")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("download", help="baixa omw-en, omw-pt e o CEFR do Zenodo; confere o MD5")
    sub.add_parser("ingest", help="carrega tudo no Neo4j (idempotente)")
    p_word = sub.add_parser("word", help="sentidos, nível, sinônimos, antônimos, hiperônimos e PT de um lema")
    p_word.add_argument("lemma")
    p_hypo = sub.add_parser("hyponyms", help="palavras abaixo de um synset, filtradas por nível CEFR")
    p_hypo.add_argument("synset_id", help="ex.: omw-en-04105893-n (o comando `word` mostra os ids)")
    p_hypo.add_argument("--depth", type=int, default=2)
    p_hypo.add_argument("--max-level", default="B1", choices=queries.LEVELS)
    sub.add_parser("stats", help=f"grava a cobertura em {REPORT.relative_to(REPORT.parents[1])}")
    sub.add_parser("bench", help="grafo vs busca vetorial; grava eval/fase2_grafo_vs_vetor.md (requer [bench])")
    p_gen = sub.add_parser("generate", help="frases de exemplo por LLM, em duas etapas (Kaggle)")
    gen = p_gen.add_subparsers(dest="step", required=True)
    p_exp = gen.add_parser("export", help="monta o arquivo que roda no Kaggle")
    p_exp.add_argument("--limit", type=int, help="só os N primeiros sentidos, para ensaio")
    p_load = gen.add_parser("load", help="valida um .jsonl gerado e grava no grafo")
    p_load.add_argument("file", type=Path)
    gen.add_parser("report", help="grava as taxas de validação e o sorteio da auditoria manual")
    args = parser.parse_args()

    if args.cmd == "download":
        ingest.download()
        return
    with driver() as d:
        if args.cmd == "ingest":
            ingest.ingest(d)
        elif args.cmd == "generate" and args.step == "export":
            senses = generate.targets(d)[: args.limit]
            generate.build_script(senses, generate.GEMMA, generate.BUILD)
            print(f"{len(senses)} sentidos; importe no Kaggle: {generate.BUILD} ({generate.BUILD.stat().st_size // 1024} KiB)")
        elif args.cmd == "generate" and args.step == "load":
            generate.load(d, args.file)
        elif args.cmd == "generate":
            generate.report(d)
            print(f"gravados {generate.REPORT} e {generate.AUDIT}")
        elif args.cmd == "word":
            senses = queries.word_info(d, args.lemma)
            if not senses:
                print(f"'{args.lemma}' não está no grafo.")
            other = sorted({s["lemma"] for s in senses} - {args.lemma})
            if other:
                print(f"'{args.lemma}' também é forma de: {', '.join(other)}")
            for s in senses:
                print(f"\n{s['lemma']} [{s['pos']}] {s['synset_id']}  {queries.fmt_levels(s['cefr'])}")
                print(f"  {s['definition']}")
                for label, key in (("sinônimos", "synonyms"), ("antônimos", "antonyms"),
                                   ("hiperônimos", "hypernyms"), ("PT", "pt")):
                    print(f"  {label}: {', '.join(s[key]) or '-'}")
                for x in s["examples"]:
                    print(f"  exemplo: {x['text']} / {x['pt']}")
        elif args.cmd == "hyponyms":
            rows = queries.hyponyms(d, args.synset_id, args.depth, args.max_level)
            for r in rows:
                print(f"{r['depth']}  {r['lemma']:<20} {queries.fmt_levels(r['cefr']):<8} {', '.join(r['pt']) or '-'}")
            print(f"\n{len(rows)} sentidos")
        elif args.cmd == "bench":
            from lexicity import bench  # importa torch: só quando pedido
            for qtype, r in bench.run(d, REPORT.parent / "fase2_grafo_vs_vetor.md").items():
                print(qtype, r)
        elif args.cmd == "stats":
            s = queries.stats(d)
            queries.write_report(s, REPORT)
            print(s, f"\ngravado em {REPORT}", sep="")


if __name__ == "__main__":
    main()
