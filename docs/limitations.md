# Limitations

## Content

- **Some visible sentences are still wrong.** After the suspect ones were rewritten and judged again, a reading of 100 shown sentences found 3 serious errors (95% interval: about 1% to 8.5%). An earlier reading, of B2-C2 only, had found 8, so the two are not directly comparable. The LLM judges catch 10 of 16 known serious errors.
- **The judges also hide good sentences**: 15.4% of the good ones in the calibration set. After one rewrite, 981 senses still have no sentence to show.
- **Most of the review was done by a language model.** Claude read both samples of 100 sentences, the place vocabulary and the added words. Human reading covered the pilot and 100 items from A1 to B1.
- **CEFR levels are estimates.** The authors of the source assigned them with an LLM. Levels of added words and grammar notes are estimates made in this project.
- **Portuguese is incomplete.** OpenWN-PT covers 77.8% of the senses with a level, and some lemmas are rare or odd.
- **Grammar notes simplify.** They were rewritten from Wikipedia and Wiktionary, with sources linked, and were not reviewed by an English teacher.

## Coverage

- WordNet 3.0 dates from 2006. 214 newer or missing items were added in `lexico_extra.jsonl`.
- 208 sentences for common senses without a level were written by Claude (`frases_extra.jsonl`) and passed only the rule validator. About 1,630 rarer word and part-of-speech pairs have no sentence.
- 2,829 WordNet multi-word verbs have no level, so they have no sentence.
- Only 13.7% of the senses with a level have an antonym.
- 18 of the 21 places have no illustrated scenes yet.

## Benchmark

Graph against vector search uses WordNet's edges as the answer key, so the graph is right by construction. The benchmark measures what embeddings lose on structural questions; it does not show that graphs are better in general.

## App

- There is no login. Whoever has the sync code can read and change that progress, and a lost code cannot be recovered.
- Reports and sync share a free Redis quota; abuse can exhaust it, and the app then works only on the device.
- The study schedule is a fixed Leitner table with right or wrong answers; it was not tuned or measured.
- Definitions in Portuguese were translated by Gemma 4 12B (10,314 senses). A model (Claude Sonnet, not a person) read 100 of them at random and found errors in 8: 2 in meaning and 6 in the Portuguese. The other translations were not reviewed.
- Pronunciation uses the voice installed on the device and is hidden when there is no English voice.
