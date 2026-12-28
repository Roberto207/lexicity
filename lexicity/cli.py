"""Comando `lexicity`: as etapas de terminal separadas da Fase 1 (baixar, ingerir, consultar, medir).
Existe porque a convenção dos projetos de estudo exige cada etapa acionável sozinha, sobre a mesma lógica do Streamlit."""
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

from lexicity import export, generate, grammar, ingest, judge, queries, reports, scenes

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
    p_exp.add_argument("--missing", action="store_true", help="sentidos com nível ou de cenas que ainda não têm frase")
    p_exp.add_argument("--limit", type=int, help="só os N primeiros sentidos, para ensaio")
    p_load = gen.add_parser("load", help="valida um .jsonl gerado e grava no grafo")
    p_load.add_argument("file", type=Path)
    p_jud = gen.add_parser("judge", help="monta os arquivos do Kaggle em que dois LLMs conferem cada frase")
    p_jud.add_argument("--calibration", action="store_true", help="só as frases já lidas, para medir os juízes")
    p_jud.add_argument("--regen", action="store_true", help="só as frases regeneradas (segunda rodada)")
    p_mark = gen.add_parser("mark", help="esconde as frases que os juízes reprovaram")
    p_mark.add_argument("answers", type=Path, help="pasta com os .jsonl dos dois juízes")
    p_mark.add_argument("--again", action="store_true", help="segunda rodada, com a regra mais tolerante a sense_ok")
    gen.add_parser("regen", help="monta o arquivo do Kaggle que reescreve as suspeitas")
    gen.add_parser("report", help="grava as taxas de validação e o sorteio da auditoria manual")
    p_def = sub.add_parser("definitions", help="definições em português por LLM, em duas etapas (Kaggle)")
    dfn = p_def.add_subparsers(dest="step", required=True)
    p_dexp = dfn.add_parser("export", help="monta os arquivos que rodam no Kaggle (só synsets sem português)")
    p_dexp.add_argument("--limit", type=int, help="só os N primeiros synsets, para ensaio")
    p_dexp.add_argument("--parts", type=int, default=1, help="divide em N arquivos, um por notebook")
    p_dload = dfn.add_parser("load", help="grava no grafo os .jsonl gerados")
    p_dload.add_argument("files", type=Path, nargs="+")
    p_rep = sub.add_parser("reports", help=f"baixa os reportes do app para data/{reports.FILE.name} (sobrescreve)")
    p_rep.add_argument("--mark", action="store_true", help="não baixa: esconde as frases que restaram no arquivo")
    p_sc = sub.add_parser("scenes", help="vocabulário das cenas por LLM: words -> senses -> load")
    sc = p_sc.add_subparsers(dest="step", required=True)
    sc.add_parser("words", help="monta o arquivo do Kaggle que propõe as palavras")
    p_sen = sc.add_parser("senses", help="monta o arquivo do Kaggle que escolhe o sentido")
    p_sen.add_argument("words", type=Path, help="saída da etapa words")
    sc.add_parser("extra", help="grava as palavras que o WordNet não tem (lexico_extra.jsonl)")
    p_sl = sc.add_parser("load", help="valida e grava as cenas no grafo")
    p_sl.add_argument("words", type=Path)
    p_sl.add_argument("senses", type=Path)
    p_show = sub.add_parser("scene", help="palavras de uma cena")
    p_show.add_argument("id", choices=list(scenes.SCENES))
    p_show.add_argument("--max-level", default="C2", choices=queries.LEVELS)
    sub.add_parser("export", help="grava em web/data os JSON que o app web lê")
    sub.add_parser("grammar", help="grava as notas de gramática (grammar.toml) no grafo")
    p_art = sub.add_parser("article", help="a ou an antes de uma palavra, pelo som")
    p_art.add_argument("text")
    args = parser.parse_args()

    if args.cmd == "download":
        ingest.download()
        return
    if args.cmd == "article":
        found = grammar.article(args.text)
        print(" ou ".join(f"{a} {args.text}" for a in found) or f"pronúncia de '{args.text}' desconhecida")
        return
    if args.cmd == "reports" and not args.mark:
        load_dotenv()
        print(f"{reports.fetch()} reportes em {reports.FILE}")
        return
    with driver() as d:
        if args.cmd == "ingest":
            ingest.ingest(d)
        elif args.cmd == "export":
            print(export.export(d))
        elif args.cmd == "grammar":
            print(f"{grammar.load(d)} notas de gramática no grafo")
        elif args.cmd == "reports":
            reports.mark(d)
        elif args.cmd == "definitions" and args.step == "load":
            generate.load_definitions(d, args.files)
        elif args.cmd == "definitions":
            items = generate.definition_items(d)[: args.limit]
            for n in range(args.parts):
                out = generate.BUILD.with_name(f"kaggle_defs_{n + 1}.py")
                generate.build_script(items[n :: args.parts], generate.GEMMA, out, generate.DEFINITION)
                print(f"{len(items[n :: args.parts])} synsets; importe no Kaggle: {out}")
        elif args.cmd == "generate" and args.step == "export":
            senses = generate.targets(d, *[generate.Q_MISSING] * args.missing)[: args.limit]
            generate.build_script(generate.example_items(senses), generate.GEMMA, generate.BUILD)
            print(f"{len(senses)} sentidos; importe no Kaggle: {generate.BUILD} ({generate.BUILD.stat().st_size // 1024} KiB)")
        elif args.cmd == "generate" and args.step == "load":
            generate.load(d, args.file)
        elif args.cmd == "generate" and args.step == "judge":
            judge.build_again(d) if args.regen else judge.build(d, args.calibration)
        elif args.cmd == "generate" and args.step == "mark":
            judge.mark(d, judge.REGEN_ITEMS if args.again else judge.ITEMS, args.answers, args.again)
        elif args.cmd == "generate" and args.step == "regen":
            judge.build_regen(d)
        elif args.cmd == "generate":
            generate.report(d)
            print(f"gravados {generate.REPORT} e {generate.AUDIT}")
        elif args.cmd == "scenes" and args.step == "load":
            for (scene, pos, status), n in sorted(scenes.load(d, args.words, args.senses).items()):
                print(f"{scene:<18} {pos:<5} {status:<20} {n}")
        elif args.cmd == "scenes" and args.step == "extra":
            print(f"{scenes.load_extra(d)} palavras novas no grafo (source = llm)")
        elif args.cmd == "scenes":
            out = generate.BUILD.with_name(f"kaggle_scene_{args.step}.py")
            n = scenes.build_words(out) if args.step == "words" else scenes.build_senses(d, args.words, out)
            print(f"{n} pedidos; importe no Kaggle: {out}")
        elif args.cmd == "scene":
            for r in queries.scene(d, args.id, args.max_level):
                print(f"{r['pos']}  {r['lemma']:<20} {queries.fmt_levels(r['cefr']):<10} {', '.join(r['pt']) or '-'}")
        elif args.cmd == "word":
            senses = queries.word_info(d, args.lemma)
            notes = grammar.notes(d, args.lemma)
            if not senses and not notes:
                print(f"'{args.lemma}' não está no grafo.")
            for n in notes:
                print(f"\nGRAMÁTICA {n['title']}  (~{n['level_est']})\n  {n['rule']}")
                print(f"  certo: {n['right']}\n  errado: {n['wrong']}\n  por quê: {n['why']}\n  fonte: {' | '.join(n['sources'])}")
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
