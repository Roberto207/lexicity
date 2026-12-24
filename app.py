"""Página Streamlit da Fase 1: consulta de palavra (R7, R8) e de palavras abaixo de um conceito (R9).
Existe para explorar o grafo sem escrever Cypher; chama as mesmas funções do CLI (R10)."""
import streamlit as st

from lexicity import cli, grammar, queries, scenes

st.set_page_config(page_title="Lexicity", layout="wide")


@st.cache_resource
def get_driver():
    """Uma conexão por processo do Streamlit, reaproveitada entre as reexecuções da página."""
    return cli.driver()


driver = get_driver()
st.title("Lexicity: grafo léxico (Fase 1)")
col_word, col_hypo = st.columns(2)

with col_word:
    st.subheader("Palavra")
    lemma = st.text_input("Lema em inglês", "kitchen").strip()
    senses = queries.word_info(driver, lemma) if lemma else []
    notes = grammar.notes(driver, lemma) if lemma else []
    for n in notes:
        st.info(f"**{n['title']}** (~{n['level_est']})  \n{n['rule']}  \n✅ {n['right']}  \n❌ {n['wrong']}  \n"
                f"{n['why']} " + " ".join(f"[Fonte]({s})" for s in n["sources"]))
    if lemma and not senses and not notes:
        st.info(f"'{lemma}' não está no grafo.")
    other = sorted({s["lemma"] for s in senses} - {lemma})
    if other:
        st.caption(f"'{lemma}' também é forma de: {', '.join(other)}")
    for s in senses:
        st.markdown(f"**{s['lemma']}** · `{s['pos']}` · **{queries.fmt_levels(s['cefr'])}** · `{s['synset_id']}`")
        st.markdown(
            f"{s['definition']}  \n"
            f"sinônimos: {', '.join(s['synonyms']) or '-'}  \n"
            f"antônimos: {', '.join(s['antonyms']) or '-'}  \n"
            f"hiperônimos: {', '.join(s['hypernyms']) or '-'}  \n"
            f"PT: {', '.join(s['pt']) or '-'}"
        )
        for x in s["examples"]:
            st.caption(f"{x['text']} / {x['pt']}")

with col_hypo:
    st.subheader("Palavras abaixo de um conceito")
    synset = st.text_input("Synset", "omw-en-04105893-n", help="Copie o id mostrado na consulta de palavra").strip()
    depth = st.slider("Profundidade", 1, queries.MAX_DEPTH, 2)
    level = st.select_slider("Nível CEFR máximo", queries.LEVELS, "B1")
    rows = queries.hyponyms(driver, synset, depth, level) if synset else []
    st.dataframe(
        [{"profundidade": r["depth"], "lema": r["lemma"], "nível": queries.fmt_levels(r["cefr"]),
          "PT": ", ".join(r["pt"])} for r in rows],
        hide_index=True,
    )
    st.caption(f"{len(rows)} sentidos")

st.divider()
st.subheader("Cenas")
scene = st.selectbox("Lugar", list(scenes.SCENES), format_func=lambda s: scenes.SCENES[s]["name"])
st.dataframe(
    [{"classe": r["pos"], "palavra": r["lemma"], "nível": queries.fmt_levels(r["cefr"]), "PT": ", ".join(r["pt"]),
      "frase": r["examples"][0]["text"] if r["examples"] else "-"} for r in queries.scene(driver, scene, level)],
    hide_index=True,
)

st.divider()
st.caption(
    "Fontes: WordNet 3.0 (omw-en:1.4) · CEFR-Annotated WordNet, Zenodo 17395388 (CC BY 4.0) · "
    "OpenWN-PT (omw-pt:1.4, CC BY-SA). Detalhes no arquivo NOTICE."
)
