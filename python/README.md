# tez-indic

The same functions as indic-nlp-library, same output, much faster. Built in Blood.

```python
import tez_indic; tez_indic.speed_up()          # code that uses indicnlp is now fast

from tez_indic import many
many.normalize(list_of_texts, 'hi')             # whole lists, on all cores
```

The `tez` command does the same for files: `tez normalize -l hi in.txt out.txt`.

Based on indic-nlp-library by Anoop Kunchukuttan (MIT).
