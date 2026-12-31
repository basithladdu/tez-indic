# 
#  Copyright (c) 2013-present, Anoop Kunchukuttan
#  All rights reserved.
#  
#  This source code is licensed under the MIT license found in the
#  LICENSE file in the root directory of this source tree.
# 

from tez_indic import loader
from tez_indic import langinfo
from tez_indic.script.indic_scripts import * 
from tez_indic.script import _vector
import math

def equal(v1,v2): 
    return 0.0 if  _vector.total( xor_vectors(v1, v2)) > 0  else 1.0

def dice(v1,v2):
    dotprod=2*_vector.dot(v1, v2)
    return dotprod/float(len(v1)+len(v2))

def jaccard(v1,v2):
    dotprod=_vector.dot(v1, v2)
    return dotprod/float(len(v1)+len(v2)-dotprod)

def cosine(v1,v2):
    dotprod=_vector.dot(v1, v2)
    norm1=_vector.dot(v1, v1)
    norm2=_vector.dot(v2, v2)
    return ((dotprod)/(math.sqrt(norm1*norm2)+0.00001))

def dotprod(v1,v2): 
    return _vector.dot(v1, v2)

def sim1(v1,v2,base=5.0): 
    return math.pow(base,dotprod(v1,v2)) 

def softmax(v1,v2): 
    return sim1(v1,v2,math.e)

def create_similarity_matrix(sim_func,slang,tlang,normalize=True):

    first,last=langinfo.COORDINATED_RANGE_START_INCLUSIVE,langinfo.COORDINATED_RANGE_END_INCLUSIVE
    a=[ get_phonetic_feature_vector(offset_to_char(o,slang),slang) for o in range(first,last+1) ]
    b=[ get_phonetic_feature_vector(offset_to_char(o,tlang),tlang) for o in range(first,last+1) ]

    if sim_func in (equal,dice,jaccard,cosine,dotprod,sim1,softmax):
        # these depend only on how many bits each vector has and how many they share
        bits=lambda v: sum(1<<i for i,x in enumerate(v) if x)
        m1,m2=[ bits(v) for v in a ],[ bits(v) for v in b ]
        n1,n2=[ _vector.total(v) for v in a ],[ _vector.total(v) for v in b ]
        known={}
        sim_mat=[]
        for i,x in enumerate(m1):
            line=[]
            for j,y in enumerate(m2):
                kind=(bin(x&y).count('1'),n1[i],n2[j])
                value=known.get(kind)
                if value is None:
                    value=known[kind]=float(sim_func(a[i],b[j]))
                line.append(value)
            sim_mat.append(line)
    else:
        sim_mat=[ [ float(sim_func(x,y)) for y in b ] for x in a ]

    if normalize: 
        sim_mat=[ [ v/total for v in line ] for line in sim_mat for total in (_vector.line_total(line),) ]

    return _vector.rows(sim_mat)
