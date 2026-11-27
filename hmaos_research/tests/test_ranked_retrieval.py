import json
from pathlib import Path
import tempfile
import unittest
from hmaos.ranked_retrieval import BM25Index,SubstringIndex,retrieve_bm25
from hmaos.retrieval import retrieve


class RankedRetrievalTests(unittest.TestCase):
    def test_cached_substring_matches_existing_retriever_including_ties(self):
        entries=[{'id':'b','title':'Tomato irrigation','summary':'Water stress irrigation'},
                 {'id':'a','title':'Water','summary':'Tomatoes irrigation'},
                 {'id':'c','title':'Maize','summary':'Irrigation N2O'}]
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'evidence.json';path.write_text(json.dumps(entries))
            index=SubstringIndex(entries)
            for query in ('water irrigation','tomato','n2o maize','abc','irrigation irrigation','a to in'):
                expected=[e['id'] for e in retrieve(query,path,limit=3)]
                self.assertEqual([entries[i]['id'] for i in index.rank(query,3)],expected)

    def test_bm25_rare_terms_and_length_normalization(self):
        entries=[{'id':'a','title':'','summary':'water '*100},
                 {'id':'b','title':'','summary':'water drought'},
                 {'id':'c','title':'','summary':'soil'}]
        index=BM25Index(entries)
        self.assertEqual(index.rank('drought water')[0],1)
        self.assertEqual(index.rank('unlisted'),[])
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'evidence.json';path.write_text(json.dumps(entries))
            self.assertEqual(retrieve_bm25('drought',path)[0]['id'],'b')
        with self.assertRaises(ValueError):BM25Index(entries,b=2)


if __name__=='__main__':unittest.main()
