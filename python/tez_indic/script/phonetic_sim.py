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
from tez_indic._later import _Later
np = _Later('numpy')
pd = _Later('pandas')
import gzip
import sys 

def equal(v1,v2): 
    return 0.0 if  np.sum( xor_vectors(v1, v2)) > 0  else 1.0

def dice(v1,v2):
    dotprod=2*float(np.dot( v1, v2.T ))
    return dotprod/float(len(v1)+len(v2))

def jaccard(v1,v2):
    dotprod=float(np.dot( v1, v2.T ))
    return dotprod/float(len(v1)+len(v2)-dotprod)

def cosine(v1,v2):
    dotprod=float(np.dot( v1, v2.T ))
    norm1=float(np.dot( v1, v1.T ))
    norm2=float(np.dot( v2, v2.T ))
    return ((dotprod)/(np.sqrt(norm1*norm2)+0.00001))

def dotprod(v1,v2): 
    return float(np.dot( v1, v2.T ))

def sim1(v1,v2,base=5.0): 
    return np.power(base,dotprod(v1,v2)) 

def softmax(v1,v2): 
    return sim1(v1,v2,np.e)

def create_similarity_matrix(sim_func,slang,tlang,normalize=True):

    first,last=langinfo.COORDINATED_RANGE_START_INCLUSIVE,langinfo.COORDINATED_RANGE_END_INCLUSIVE
    a=[ get_phonetic_feature_vector(offset_to_char(o,slang),slang) for o in range(first,last+1) ]
    b=[ get_phonetic_feature_vector(offset_to_char(o,tlang),tlang) for o in range(first,last+1) ]

    if sim_func in (equal,dice,jaccard,cosine,dotprod,sim1,softmax):
        # these depend only on how many bits each vector has and how many they share
        m1,m2=np.array(a),np.array(b)
        shared=m1@m2.T
        kinds=shared*10000+m1.sum(axis=1)[:,None]*100+m2.sum(axis=1)[None,:]
        found,where,back=np.unique(kinds,return_index=True,return_inverse=True)
        values=np.array([ sim_func(a[k//len(b)],b[k%len(b)]) for k in where.tolist() ],dtype=float)
        sim_mat=values[back].reshape(len(a),len(b))
    else:
        sim_mat=np.array([ [ sim_func(x,y) for y in b ] for x in a ],dtype=float)

    if normalize: 
        sums=np.sum(sim_mat, axis=1)
        sim_mat=(sim_mat.transpose()/sums).transpose()

    return sim_mat

