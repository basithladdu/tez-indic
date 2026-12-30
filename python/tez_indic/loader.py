# 
#  Copyright (c) 2013-present, Anoop Kunchukuttan
#  All rights reserved.
#  
#  This source code is licensed under the MIT license found in the
#  LICENSE file in the root directory of this source tree.
# 

from tez_indic import common
from tez_indic.script import indic_scripts
from tez_indic.script import english_script
from tez_indic.transliterate import unicode_transliterate

def load():
    """
        Initializes the Indic NLP library. Clients should call this method before using the library. 

        Any module requiring initialization should have a init() method, to which a call must be made from this method 
    """

    ### Order of intialization may matter 

    # Common has to be loaded first to get access to resources 
    common.init()

    ## The Indic scripts module reads its tables when they are first used

    ## Initialization of English scripts module 
    english_script._init_arpabet()

    ## Initialization of unicode_transliterate module 
    unicode_transliterate.init()


