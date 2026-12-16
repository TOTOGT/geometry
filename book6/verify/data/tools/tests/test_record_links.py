import sys,tempfile,json,unittest,shutil
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'translation/site'))
import present as pr, gen_site as gen, check_site as check

class Links(unittest.TestCase):
 def test_record_links(self):
  c=json.loads((root/'translation/site/book6.site.json').read_text())
  site=object.__new__(gen.Site)
  site.cfg=c
  self.assertEqual(len(c['corrections']),4)
  with tempfile.TemporaryDirectory() as tmp, patch.object(pr,'dots',return_value=''),patch.object(pr,'tex_span',return_value=''),patch.object(pr,'title_of',return_value='example'):
   t=Path(tmp)
   v=t/'book6/verify'
   for f in ['u','s','data']:(v/f).mkdir(parents=True)
   (v/'data/manifest.json').write_text('{"files":{}}')
   shutil.copy(root/'vol2-toymodel.html',t)
   for uid,url in c['corrections'].items():
    u=dict(id=uid,role='supporting-lemma',lean={'status':'NONE'},slu='',math='')
    for depth,name in [(0,'library.html'),(1,'s/pd.html')]:
     h=pr.card(site,u,depth)
     self.assertIn('PHAT LƎ∀N SLU',h)
     self.assertIn(url,h)
     with (v/name).open('a') as f:f.write(h)
    (v/'u'/(uid+'.html')).write_text(pr.record_brand(c)+pr.correction_link(c,uid,1))
    self.assertIn('book6/verify/u/'+uid+'.html',(t/'vol2-toymodel.html').read_text())
   self.assertEqual(check.check(str(v))[1],[])
   f=v/'library.html'
   f.write_text(f.read_text().replace('#phase-drift','#bad-anchor'))
   self.assertTrue(any('missing anchor' in x for x in check.check(str(v))[1]))
