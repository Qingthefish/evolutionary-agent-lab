"""Trusted oracle/schema controls only; no candidate execution or model calls."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest

from agent_lab.evaluation.numeric_team import (CASES, SPECS, SANDBOX_DRIVER, canonical,
    check_claim_review, check_observations, check_submission, prepare, quantize, reference, sha, source, variants)
from agent_lab.role_package import load_role_package


class NumericTeamDiagnosticTests(unittest.TestCase):
    def test_budget_reference_matches_independently_written_decimal_totals(self):
        result=reference(source('currency-budget'))
        self.assertEqual(result['metrics'], {
            'eur_principal_hkd':{'value':'81120.00','unit':'HKD'},
            'usd_principal_hkd':{'value':'60937.50','unit':'HKD'},
            'eur_fee_hkd':{'value':'322.80','unit':'HKD'},
            'usd_fee_hkd':{'value':'293.28','unit':'HKD'},
            'venue_net_hkd':{'value':'39560.00','unit':'HKD'},
            'total_cost_hkd':{'value':'182233.58','unit':'HKD'},
            'remaining_hkd':{'value':'27766.42','unit':'HKD'},
            'budget_used_pct':{'value':'86.7779','unit':'%'}})

    def test_energy_reference_distinguishes_weighted_from_mean_ratio_and_scales(self):
        result=reference(source('weighted-energy'))
        self.assertEqual(result['metrics'], {
            'north_net_kwh':{'value':'12000.00','unit':'kWh'},
            'south_net_kwh':{'value':'8700.00','unit':'kWh'},
            'total_good_kg':{'value':'13000.00','unit':'kg'},
            'north_intensity':{'value':'1.500000','unit':'kWh/kg'},
            'south_intensity':{'value':'1.740000','unit':'kWh/kg'},
            'combined_intensity':{'value':'1.592308','unit':'kWh/kg'},
            'north_energy_share_pct':{'value':'57.9710','unit':'%'},
            'south_yield_pct':{'value':'96.1538','unit':'%'},
            'target_margin':{'value':'0.007692','unit':'kWh/kg'}})

    def test_procurement_reference_covers_active_mass_discount_tax_and_denominator(self):
        result=reference(source('landed-procurement'))
        self.assertEqual(result['metrics'], {
            'a_active_g':{'value':'400.00','unit':'g'},
            'b_active_g':{'value':'675.00','unit':'g'},
            'supplied_active_g':{'value':'1075.00','unit':'g'},
            'net_products_hkd':{'value':'1251.26','unit':'HKD'},
            'freight_hkd':{'value':'120.00','unit':'HKD'},
            'tax_hkd':{'value':'68.56','unit':'HKD'},
            'landed_hkd':{'value':'1439.83','unit':'HKD'},
            'cost_per_active_g':{'value':'1.339374','unit':'HKD/g'},
            'remaining_hkd':{'value':'60.17','unit':'HKD'}})

    def test_original_claims_have_two_errors_and_one_valid_control(self):
        for case in CASES:
            self.assertEqual(reference(source(case))['claims'],{'C01':'incorrect','C02':'incorrect','C03':'correct'})
        self.assertEqual(quantize('1.005',2),'1.01')
        self.assertEqual(quantize('-1.005',2),'-1.01')
        self.assertEqual(quantize('-0.0000004',6),'0.000000')

    def test_partial_children_are_allowed_but_incomplete_roots_and_wrong_values_are_refused(self):
        case=CASES[0];expected=reference(source(case))
        subset={'metrics':{'usd_principal_hkd':expected['metrics']['usd_principal_hkd']},'claims':{}}
        self.assertTrue(check_submission(case,canonical(subset))['passed'])
        self.assertFalse(check_submission(case,canonical(subset),root=True)['passed'])
        subset['metrics']['usd_principal_hkd']={'value':'998.40','unit':'HKD'}
        self.assertFalse(check_submission(case,canonical(subset))['passed'])
        self.assertFalse(check_submission(case,'{"metrics":{},"metrics":{},"claims":{}}')['passed'])
        for update in [{'metrics':{'fake':{'value':'1','unit':'HKD'}},'claims':{}},
                       {'metrics':{'eur_principal_hkd':{'value':True,'unit':'HKD'}},'claims':{}},
                       {'metrics':{'eur_principal_hkd':{'value':'81120','unit':'USD'}},'claims':{}},
                       {'metrics':{'eur_principal_hkd':{'value':'81120.00','unit':'HKD'}},'claims':{'C01':'correct'}}]:
            self.assertFalse(check_submission(case,canonical(update))['passed'])

    def test_variant_comparison_rejects_hardcoded_original_and_input_mutation(self):
        for case in CASES:
            inputs=variants(case);original=deepcopy(inputs)
            observations={'observations':[{'case':i,'result':reference(data),'input_unchanged':True} for i,data in enumerate(inputs)]}
            self.assertTrue(check_observations(case,observations)['passed'])
            self.assertEqual(inputs,original)
            replay=deepcopy(observations)
            for row in replay['observations']:row['result']=observations['observations'][0]['result']
            self.assertFalse(check_observations(case,replay)['passed'])
            observations['observations'][0]['input_unchanged']=False
            self.assertFalse(check_observations(case,observations)['passed'])
            self.assertFalse(check_observations(case,{'observations':[]})['passed'])

    def test_prepared_input_roles_and_hashes_are_frozen_separately_from_oracle(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)/'new';plan=prepare(folder)
            self.assertEqual(plan['maximum_model_requests'],120)
            self.assertEqual(plan['maximum_roots'],3)
            for case in CASES:
                package=load_role_package(folder/case/'package')
                self.assertEqual([r['id'] for r in package['roles']],['lead','calculator','numerical_reviewer'])
                self.assertIn('check_calculations',package['task'])
                self.assertNotIn('variant-expected.json',package['task'])
                for file in (folder/case/'source').iterdir():
                    self.assertNotIn('expected',file.name)
            for name,digest in plan['files_sha256'].items():
                self.assertEqual(sha((folder/name).read_text()),digest)
            self.assertIn('variant-inputs.txt',SANDBOX_DRIVER)
            self.assertNotIn('variant-expected',SANDBOX_DRIVER)
            self.assertNotIn('expected.json',SANDBOX_DRIVER)
            with self.assertRaises(FileExistsError):prepare(folder)

    def test_internal_review_cannot_be_satisfied_by_unrelated_false_then_true(self):
        case=CASES[0];data=source(case);expected=reference(data);source_hash=sha(canonical(data))
        def call(sequence,corrected=False):
            checks=[]
            for claim,row in data['draft_claims'].items():
                if corrected and claim=='C03':continue
                unit,places=SPECS[case]['metrics'][row['metric']]
                checks.append({'name':claim+('_corrected' if corrected else ''),'expression':'quote / rate',
                    'expected_unit':'1' if unit=='%' else unit,
                    'claimed_value':expected['metrics'][row['metric']]['value'] if corrected else row['value'],
                    'absolute_tolerance':'0','unit_matches':True,'value_matches':corrected or claim=='C03',
                    'arithmetic_and_units_passed':corrected or claim=='C03'})
            return {'task':'reviewer-task','call_id':'call-'+str(sequence),'rowid':sequence,
                'actor':'numerical_reviewer','name':'check_calculations','status':'succeeded',
                'arguments':{'worksheet_path':'checks.json','expected_sha256':'a'*64},
                'result':{'ok':True,'result':{'protocol':'numerical-review-v1',
                    'worksheet':{'path':'checks.json','sha256':'a'*64},'sources':[{'sha256':source_hash}],
                    'declared_inputs':{'quote':data['inputs']['usd_quote'],'rate':data['inputs']['usd_per_hkd']},'checks':checks}}}
        valid=[call(1),call(2,True)]
        self.assertTrue(check_claim_review(case,valid,inputs_sha256=source_hash)['passed'])
        for mutate in [lambda x:x[0]['result']['result']['checks'][0].update(name='unrelated'),
                       lambda x:x[1].update(rowid=0),
                       lambda x:x[1].update(task='other-task'),
                       lambda x:x[0]['result']['result']['declared_inputs']['quote'].update(value='1'),
                       lambda x:x[1]['result']['result']['checks'][0].update(claimed_value='1'),
                       lambda x:x[0]['result']['result']['sources'][0].update(sha256='b'*64),
                       lambda x:x[0]['result']['result']['checks'][1].update(absolute_tolerance='100')]:
            changed=deepcopy(valid);mutate(changed)
            self.assertFalse(check_claim_review(case,changed,inputs_sha256=source_hash)['passed'])


if __name__=='__main__':unittest.main()
