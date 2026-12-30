"""Words that end in a line end, which the library's word splitter lets through.
Usage: python test_line_end.py RESOURCES CORPUS_DIR LANGUAGE"""
import sys, tez_indic
from indicnlp import common; common.set_resources_path(sys.argv[1])
l = sys.argv[3]
from indicnlp.morph.unsupervised_morph import UnsupervisedMorphAnalyzer as Old
from tez_indic.morph.unsupervised_morph import UnsupervisedMorphAnalyzer as New
a, b = Old(l), New(l)
words = list(dict.fromkeys(open(f'{sys.argv[2]}/{l}.txt', encoding='utf-8').read(400_000).split()))[:4000]
print(l, sum(a.morph_analyze(w + '\n') == b.morph_analyze(w + '\n') for w in words), 'of', len(words), 'the same')
