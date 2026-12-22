from pathlib import Path
import os, unittest
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class FieldChargeWorkflow(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p=sync_playwright().start()
  cls.b=cls.p.chromium.launch(**({'executable_path':os.environ['GUIDE_TEST_BROWSER']} if os.environ.get('GUIDE_TEST_BROWSER') else {}))
 @classmethod
 def tearDownClass(cls): cls.b.close();cls.p.stop()
 def setUp(self):
  self.page=self.b.new_page(viewport={'width':390,'height':844})
  self.page.set_default_timeout(3500)
  self.errors=[];self.page.on('pageerror',lambda e:self.errors.append(str(e)))
  self.page.goto((ROOT/'index.html').as_uri())
  self.page.locator('aside [data-page=charge]').evaluate('(e)=>e.click()')
  self.page.locator('#q-ref [data-r="32"]').click()
 def tearDown(self): self.page.close();self.assertEqual(self.errors,[])
 def select(self,u,tons,mode='cool'):
  self.page.select_option('#q-unit',u)
  self.page.select_option('#q-tons',str(tons))
  self.page.select_option('#q-operation',mode)
 def set(self,**fields):
  for key,val in fields.items():self.page.locator('#q-'+key).fill(str(val))
 def out(self):return self.page.locator('#q-out').inner_text()
 def test_fit_procedure_selection_does_not_erase_entered_readings(self):
  self.select('DH6VS',3);self.set(od=85,ls=105,lt=93)
  self.page.select_option('#q-fit-procedure','test')
  self.assertEqual(self.page.locator('#q-ls').input_value(),'105')
  self.assertEqual(self.page.locator('#q-lt').input_value(),'93')
  self.assertIn('OVERCHARGED',self.out())
 def test_fit_targets_visible_without_gauge_readings(self):
  self.select('DH6VS',3);self.set(od=85)
  self.assertIn('9 ± 1',self.out());self.assertIn('15 ± 1',self.out())
 def test_dh7tc_low_stage_charge_reference(self):
  self.select('DH7TC',3);self.set(od=85,ls=105,lt=99,ss=45,st=61)
  self.assertIn('6 ± 1',self.out());self.assertIn('16 ± 1',self.out());self.assertIn('IOD-4056B',self.out())
  self.assertIn('within target',self.out())
 def test_dc7tc_five_ton_different_target(self):
  self.select('DC7TC',5);self.set(od=85,ls=105,lt=99,ss=45,st=56)
  self.assertIn('6 ± 1',self.out());self.assertIn('11 ± 1',self.out());self.assertIn('IOD-4061C',self.out())
  self.assertIn('within target',self.out())
 def test_dh6vs_heating_reference_at_actual_table_row(self):
  self.select('DH6VS',3,'heat')
  self.page.select_option('#q-heat-match','DFVE36CP1300A*')
  self.page.select_option('#q-heat-return','70')
  self.page.select_option('#q-heat-outdoor','47')
  self.page.locator('#q-heat-vapor').fill('329')
  self.page.locator('#q-heat-suction').fill('98')
  t=self.page.locator('#q-heat-results').inner_text()
  for value in ['1260','329','98','309','349','93','103','within reference']:self.assertIn(value,t)
  self.assertNotIn('add refrigerant',t);self.assertNotIn('remove refrigerant',t)
 def test_dh6vs_chart_not_used_for_wrong_indoor_unit(self):
  self.select('DH6VS',3,'heat')
  self.page.select_option('#q-heat-match','other')
  self.page.select_option('#q-heat-return','70')
  self.page.select_option('#q-heat-outdoor','47')
  self.assertIn('No pressure reference',self.page.locator('#q-heat-results').inner_text())
  self.assertTrue(self.page.locator('#q-lp').is_hidden())
  self.page.select_option('#q-operation','cool')
  self.assertTrue(self.page.locator('#q-heat-reference').is_hidden())
  self.assertTrue(self.page.locator('#q-lp').is_visible())
 def test_dh7tc_line_set_uses_its_own_rate(self):
  self.select('DH7TC',3)
  self.page.locator('#q-line summary').click()
  self.page.select_option('#q-pipe','0.58')
  self.set(len=35,factory=100)
  t=self.page.locator('#q-line-out').inner_text()
  self.assertIn('11.6 oz',t);self.assertIn('111.6 oz',t);self.assertIn('IOD-4056B',t)
 def test_dc7tc_3_ton_and_outdoor_limit(self):
  self.select('DC7TC',3);self.set(od=55,ls=105,lt=98)
  self.assertIn('below the 60',self.out());self.assertIn('7 ± 1',self.out())
  self.assertNotIn('charge is OK',self.out())
  self.set(od=85);self.assertIn('within target',self.out())
 def test_exact_tc_model_opens_charge_sheet(self):
  self.page.locator('aside [data-page=models]').evaluate('(e)=>e.click()')
  self.page.locator('#eu-query').fill('DC7TCA4810A')
  self.page.locator('#eu-search').evaluate('(e)=>e.dispatchEvent(new Event("submit",{bubbles:true,cancelable:true}))')
  self.page.locator('[data-eu-tab=charging]').click()
  self.assertTrue(self.page.locator('#eu-open-charge').is_visible())
  self.page.locator('#eu-open-charge').click()
  self.assertEqual(self.page.locator('#q-unit').input_value(),'DC7TC')
  self.assertEqual(self.page.locator('#q-tons').input_value(),'4')
 def test_dh7tc_heating_comparison_is_not_a_charge_verdict(self):
  self.select('DH7TC',3,'heat')
  self.page.locator('#q-heating-location').check()
  self.set(ss=40,st=45)
  self.assertIn('5 °F',self.out());self.assertIn('within reference',self.out())
  self.assertIn('by weight',self.out());self.assertNotIn('remove refrigerant',self.out())
 def test_preselection_keeps_concrete_conditional_answer(self):
  self.select('DH6VS',3);self.set(od=85,ls=105,lt=100)
  self.assertIn('If TEST or FULL is actually running',self.out());self.assertIn('UNDERCHARGED',self.out())
 def test_dh6vs_all_sizes_have_their_printed_reference(self):
  for size,match,cfm,vap,suc in [('1.5','DFVE24BP1300A*',610,342,109),('2','DFVE24BP1300A*',800,343,102),('2.5','DFVE36CP1300A*',1010,329,97),('3','DFVE36CP1300A*',1260,329,98),('3.5','DFVE48DP1300A*',1320,346,97),('4','DFVE48DP1300A*',1380,365,95),('5','DFVE60DP1300A*',1640,364,96)]:
   self.select('DH6VS',size,'heat')
   self.page.select_option('#q-heat-match',match);self.page.select_option('#q-heat-return','70');self.page.select_option('#q-heat-outdoor','47')
   t=self.page.locator('#q-heat-results').inner_text()
   self.assertIn(str(cfm),t);self.assertIn(f'{vap} ± 20',t);self.assertIn(f'{suc} ± 5',t)
if __name__=='__main__':unittest.main()
