# Data desk stage 1: data and sources

The kind owns this stage: no studio stage gathers data.

**For.** Numbers a reader or a fact checker can trace. **Takes.** Datasets (CSV, spreadsheet, JSON), documents,
the question the piece answers.

**Makes.**
1. The clean table: one row per observation, units and dates in every column header.
2. The source note: for each column, who published it, the page or file, the date published, how it was collected.
3. The cleaning script: reads the raw inputs and writes the clean table, so the table can be rebuilt.

**Operations.** `sandbox.run` with your own Python over the inputs.

**Check that ends it.** Every value traces to a named source; the script reruns to the same table byte for byte; no
value is typed by hand into the clean table.

**World holds.** Raw inputs under assets, the cleaning script and source note as source; the clean table is rebuilt.

**Usual failures.** A figure copied from an article with no original source. Mixed units in one column. Percentages
of different bases compared as if equal.

**Hosted.** Code first.

**Ask the index.** How do I keep a source note per column? How do I check two datasets use the same units?
