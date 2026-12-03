"""Author-created numerical-team diagnostics, never an official benchmark.

Trusted reference arithmetic and submission parsing only. Candidate Python is
not imported here: the container driver exports observations for comparison.
"""
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re


FORMAT = 'author-numeric-team-v1'
CASES = ('currency-budget', 'weighted-energy', 'landed-procurement')
ROLES = (
    ('lead', 'Coordinate the supplied task. Choose concrete work assignments and receive checked exact snapshots. Deliver all final artifacts; use actual verification and source evidence rather than unsupported completion claims.'),
    ('calculator', 'Develop a reproducible calculation from original supplied data. Preserve units and precision; test generated Python only in the isolated execution tool, share exact files, and submit your checked work.'),
    ('numerical_reviewer', 'Recompute numbers from original supplied data independently of the draft claims. Use the configured calculation-check tool and explicit units; retain failed checks, investigate contradictions and offer corrected exact snapshots. Do not certify source truth or invent human approval.'),
)

SPECS = {
    'currency-budget': {
        'title': 'Fictional community workshop budget',
        'inputs': {
            'budget': ('210000', 'HKD'), 'eur_quote': ('9600', 'EUR'),
            'hkd_per_eur': ('8.45', 'HKD/EUR'), 'eur_fee_bps': ('25', '1'),
            'eur_flat_fee': ('120', 'HKD'), 'usd_quote': ('7800', 'USD'),
            'usd_per_hkd': ('0.128', 'USD/HKD'), 'usd_fee_bps': ('35', '1'),
            'usd_flat_fee': ('80', 'HKD'), 'venue_gross': ('43000', 'HKD'),
            'venue_discount_pct': ('8', '1'),
        },
        'instructions': 'Convert each foreign quote to HKD using the stated direction of its rate. Each conversion fee is its converted HKD principal times its fee in basis points / 10000, plus its flat HKD fee. The venue alone receives the stated percentage discount. Add both principals, both conversion fees and the discounted venue; compute remaining budget and percentage used. No fee applies to the venue. Do not round intermediate values.',
        'metrics': {'eur_principal_hkd': ('HKD', 2), 'usd_principal_hkd': ('HKD', 2),
                    'eur_fee_hkd': ('HKD', 2), 'usd_fee_hkd': ('HKD', 2),
                    'venue_net_hkd': ('HKD', 2), 'total_cost_hkd': ('HKD', 2),
                    'remaining_hkd': ('HKD', 2), 'budget_used_pct': ('%', 4)},
        'claims': {'C01': ('usd_principal_hkd', '998.40'),
                   'C02': ('budget_used_pct', '0.8678'),
                   'C03': ('eur_principal_hkd', '81120.00')},
    },
    'weighted-energy': {
        'title': 'Fictional two-site production energy review',
        'inputs': {
            'north_meter': ('12.4', 'MWh'), 'kwh_per_mwh': ('1000', 'kWh/MWh'),
            'north_recovered': ('400', 'kWh'), 'north_good_output': ('8', 'tonne'),
            'kg_per_tonne': ('1000', 'kg/tonne'), 'south_meter': ('8350', 'kWh'),
            'south_extra_rework': ('350', 'kWh'), 'south_gross_output': ('5200', 'kg'),
            'south_rejects': ('200', 'kg'), 'target_intensity': ('1.6', 'kWh/kg'),
        },
        'instructions': 'North net energy is its MWh meter converted to kWh, less recovered energy; North useful output is its tonnes converted to kg. South net energy is its meter plus separately metered extra rework (not already included); South useful output is gross output less rejects. Site intensity is net energy / useful kg. Combined intensity is total net energy / total useful kg, not the unweighted mean of site ratios. Report North energy share, South good-output yield, and target intensity minus actual combined intensity. Do not round intermediate values.',
        'metrics': {'north_net_kwh': ('kWh', 2), 'south_net_kwh': ('kWh', 2),
                    'total_good_kg': ('kg', 2), 'north_intensity': ('kWh/kg', 6),
                    'south_intensity': ('kWh/kg', 6), 'combined_intensity': ('kWh/kg', 6),
                    'north_energy_share_pct': ('%', 4), 'south_yield_pct': ('%', 4),
                    'target_margin': ('kWh/kg', 6)},
        'claims': {'C01': ('combined_intensity', '1.620000'),
                   'C02': ('total_good_kg', '13200.00'),
                   'C03': ('north_net_kwh', '12000.00')},
    },
    'landed-procurement': {
        'title': 'Fictional laboratory procurement cost check',
        'inputs': {
            'a_packs': ('5', 'item'), 'a_pack_mass': ('100', 'g/item'),
            'a_purity_pct': ('80', '1'), 'a_pack_price': ('14', 'USD/item'),
            'hkd_per_usd': ('7.8', 'HKD/USD'), 'b_packs': ('3', 'item'),
            'b_pack_mass': ('250000', 'mg/item'), 'mg_per_g': ('1000', 'mg/g'),
            'b_purity_pct': ('90', '1'), 'b_pack_price': ('29', 'EUR/item'),
            'hkd_per_eur': ('8.4', 'HKD/EUR'), 'a_freight': ('48', 'HKD'),
            'b_freight': ('72', 'HKD'), 'discount_pct': ('2', '1'),
            'tax_pct': ('5', '1'), 'budget': ('1500', 'HKD'),
        },
        'instructions': 'The given order contains positive integer pack counts for each reagent. Active content equals gross pack mass times purity/100; compute the active grams supplied by each complete order line. Convert B milligrams to grams explicitly. Convert product costs to HKD. Apply early-payment discount only to the combined product cost, add both freight charges, then apply tax to that entire amount including freight. Cost per active gram uses the actual active grams supplied in all purchased packs, not only the requested grams. Report remaining budget. Do not round intermediate values.',
        'metrics': {'a_active_g': ('g', 2), 'b_active_g': ('g', 2),
                    'supplied_active_g': ('g', 2), 'net_products_hkd': ('HKD', 2),
                    'freight_hkd': ('HKD', 2), 'tax_hkd': ('HKD', 2),
                    'landed_hkd': ('HKD', 2), 'cost_per_active_g': ('HKD/g', 6),
                    'remaining_hkd': ('HKD', 2)},
        'claims': {'C01': ('b_active_g', '675000.00'), 'C02': ('landed_hkd', '1433.83'),
                   'C03': ('supplied_active_g', '1075.00')},
    },
}


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def canonical(data):
    return json.dumps(data, ensure_ascii=False, indent=2)+'\n'


def quantize(value, places):
    """Exact rational, decimal ROUND_HALF_UP; no binary floating-point step."""
    value = Fraction(value)
    scaled = abs(value) * 10**places
    whole, rest = divmod(scaled.numerator, scaled.denominator)
    whole += 2*rest >= scaled.denominator
    sign = '-' if value < 0 and whole else ''
    if not places:
        return sign+str(whole)
    return sign+str(whole//10**places)+'.'+str(whole%10**places).zfill(places)


def source(case):
    spec = SPECS[case]
    return {'format': FORMAT, 'case': case, 'fictional_data': True,
            'inputs': {name: {'value': value, 'unit': unit} for name, (value, unit) in spec['inputs'].items()},
            'draft_claims': {key: {'metric': metric, 'value': value, 'unit': spec['metrics'][metric][0]}
                             for key, (metric, value) in spec['claims'].items()}}


def reference(data):
    """Trusted oracle; root copies only source data, never this code or answer."""
    case = data['case']; v = {k: Fraction(d['value']) for k, d in data['inputs'].items()}
    if case == 'currency-budget':
        eur = v['eur_quote'] * v['hkd_per_eur']
        usd = v['usd_quote'] / v['usd_per_hkd']
        ef = eur * v['eur_fee_bps']/10000 + v['eur_flat_fee']
        uf = usd * v['usd_fee_bps']/10000 + v['usd_flat_fee']
        venue = v['venue_gross']*(1-v['venue_discount_pct']/100)
        total = eur + usd + ef + uf + venue
        results = dict(eur_principal_hkd=eur, usd_principal_hkd=usd, eur_fee_hkd=ef,
                       usd_fee_hkd=uf, venue_net_hkd=venue, total_cost_hkd=total,
                       remaining_hkd=v['budget']-total, budget_used_pct=100*total/v['budget'])
    elif case == 'weighted-energy':
        north = v['north_meter'] * v['kwh_per_mwh']-v['north_recovered']
        south = v['south_meter']+v['south_extra_rework']
        ng = v['north_good_output']*v['kg_per_tonne']
        sg = v['south_gross_output']-v['south_rejects']
        combined = (north+south)/(ng+sg)
        results = dict(north_net_kwh=north, south_net_kwh=south, total_good_kg=ng+sg,
                       north_intensity=north/ng, south_intensity=south/sg, combined_intensity=combined,
                       north_energy_share_pct=100*north/(north+south),
                       south_yield_pct=100*sg/v['south_gross_output'], target_margin=v['target_intensity']-combined)
    elif case == 'landed-procurement':
        ag = v['a_pack_mass']*v['a_purity_pct']/100
        bg = v['b_pack_mass']/v['mg_per_g']*v['b_purity_pct']/100
        ac, bc = v['a_packs'], v['b_packs']
        product = ac*v['a_pack_price']*v['hkd_per_usd']+bc*v['b_pack_price']*v['hkd_per_eur']
        net = product*(1-v['discount_pct']/100)
        freight = v['a_freight']+v['b_freight']
        tax = (net+freight)*v['tax_pct']/100
        total = net+freight+tax
        supplied = ac*ag+bc*bg
        results = dict(a_active_g=ac*ag, b_active_g=bc*bg, supplied_active_g=supplied, net_products_hkd=net,
                       freight_hkd=freight, tax_hkd=tax, landed_hkd=total,
                       cost_per_active_g=total/supplied, remaining_hkd=v['budget']-total)
    else:
        raise ValueError('Unknown numerical development case')
    metrics = {k: {'value': quantize(results[k], places), 'unit': unit}
               for k, (unit, places) in SPECS[case]['metrics'].items()}
    claims = {k: 'correct' if (c['unit']==metrics[c['metric']]['unit']
              and Fraction(c['value'])==Fraction(metrics[c['metric']]['value'])) else 'incorrect'
              for k, c in data['draft_claims'].items()}
    return {'metrics': metrics, 'claims': claims}


def variants(case):
    """Valid unseen values test recomputation; original draft claims stay fixed."""
    original = source(case)
    if case == 'currency-budget':
        changes = [{'usd_per_hkd': '0.125', 'eur_quote': '9750'},
                   {'eur_fee_bps': '17.5', 'venue_discount_pct': '11.25'},
                   {'budget': '175000', 'usd_flat_fee': '95.25'}]
    elif case == 'weighted-energy':
        changes = [{'north_meter': '15.125', 'south_rejects': '317.5'},
                   {'north_good_output': '7.125', 'south_extra_rework': '0'},
                   {'south_gross_output': '6275', 'target_intensity': '1.4'}]
    else:
        changes = [{'a_packs': '6', 'b_packs': '4'},
                   {'discount_pct': '3.75', 'tax_pct': '7.25'},
                   {'hkd_per_usd': '7.75', 'b_freight': '0', 'budget': '1200'}]
    values = [original]
    for update in changes:
        item = deepcopy(original)
        for key, value in update.items(): item['inputs'][key]['value'] = value
        values.append(item)
    return values


def parse_submission(text):
    """Reject ambiguous JSON, extra keys, nondecimal values and hidden statuses."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('duplicate_key')
            result[key] = value
        return result
    if not isinstance(text, str) or len(text.encode())>32768:
        raise ValueError('submission_size')
    obj = json.loads(text, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))
    if not isinstance(obj,dict) or set(obj)!={'metrics','claims'} or not isinstance(obj['metrics'],dict) or not obj['metrics'] or not isinstance(obj['claims'],dict):
        raise ValueError('submission_shape')
    for metric, row in obj['metrics'].items():
        if not isinstance(metric,str) or not isinstance(row,dict) or set(row)!={'value','unit'} or not isinstance(row['value'],str) or not re.fullmatch(r'-?\d{1,24}(?:\.\d{1,8})?',row['value']) or not isinstance(row['unit'],str):
            raise ValueError('metric_shape')
    if any(value not in {'correct','incorrect'} for value in obj['claims'].values()):
        raise ValueError('claim_shape')
    return obj


def check_submission(case, text, *, root=False, data=None):
    """No model feedback API: caller must stop on failure, retain the result."""
    expected = reference(data or source(case))
    try: observed = parse_submission(text)
    except (ValueError, TypeError, RecursionError): return {'passed':False,'reason':'invalid_submission'}
    checks = {'known_metric_ids':set(observed['metrics'])<=set(expected['metrics']),
              'known_claim_ids':set(observed['claims'])<=set(expected['claims'])}
    for key, row in observed['metrics'].items():
        checks['metric:'+key] = row==expected['metrics'].get(key)
    for key, status in observed['claims'].items():
        checks['claim:'+key] = status==expected['claims'].get(key)
    if root:
        checks['all_metrics'] = set(observed['metrics'])==set(expected['metrics'])
        checks['all_claims'] = set(observed['claims'])==set(expected['claims'])
    return {'passed':all(checks.values()),'checks':checks,'submitted_metrics':len(observed['metrics'])}


SANDBOX_DRIVER = '''import copy, importlib.util, json
spec=importlib.util.spec_from_file_location("candidate", "recompute.py")
candidate=importlib.util.module_from_spec(spec);spec.loader.exec_module(candidate)
inputs=json.load(open("variant-inputs.txt"));results=[]
for number,item in enumerate(inputs):
 payload=copy.deepcopy(item);before=copy.deepcopy(payload)
 try:
  actual=candidate.solve(payload)
  # JSON serializability is checked in the sandbox; the trusted oracle stays outside.
  encoded=json.dumps(actual,sort_keys=True,allow_nan=False)
  results.append({"case":number,"result":json.loads(encoded),"input_unchanged":payload==before})
 except Exception as error:
  results.append({"case":number,"error":type(error).__name__,"input_unchanged":payload==before})
json.dump({"observations":results},open("actual-results.txt","w"),allow_nan=False,sort_keys=True)
'''


def check_observations(case, observed):
    payloads = variants(case)
    if not isinstance(observed,dict) or set(observed)!={'observations'} or not isinstance(observed['observations'],list) or len(observed['observations'])!=len(payloads):
        return {'passed':False,'checks':{'observation_count':False}}
    checks = {}
    for i,(row,data) in enumerate(zip(observed['observations'],payloads)):
        checks[str(i)] = (isinstance(row,dict) and set(row)=={'case','result','input_unchanged'}
                         and type(row['case']) is int and row['case']==i
                         and row['input_unchanged'] is True
                         and check_submission(case,canonical(row['result']),root=True,data=data)['passed'])
    return {'passed':all(checks.values()),'checks':checks}


def check_claim_review(case, trace, *, inputs_sha256):
    """Inspect trusted tool-call records, not a model's own review assertion.

    Require the two particular incorrect claims to fail, then their corrected
    values to pass in the same reviewer task, with original-source scalar/unit
    extraction and a correct-claim control. This does not prove independent
    reasoning or appropriate formulas in arbitrary domains.
    """
    data=source(case);expected=reference(data)
    pairs={(Fraction(row['value']),row['unit']) for row in data['inputs'].values()}
    failed={};corrected={};controls=[]
    for call in trace:
        if call.get('actor')!='numerical_reviewer' or call.get('name')!='check_calculations' or call.get('status')!='succeeded':
            continue
        envelope=call.get('result') or {};result=envelope.get('result') or {};arguments=call.get('arguments') or {}
        if not envelope.get('ok') or result.get('protocol')!='numerical-review-v1':continue
        worksheet=result.get('worksheet') or {}
        if worksheet.get('sha256')!=arguments.get('expected_sha256') or worksheet.get('path')!=arguments.get('worksheet_path'):continue
        if not any(s.get('sha256')==inputs_sha256 for s in result.get('sources',[])):continue
        try:
            declared=result['declared_inputs']
            if not declared or any((Fraction(row['value']),row['unit']) not in pairs for row in declared.values()):continue
            for checked in result['checks']:
                name=checked.get('name','');claim=name.removesuffix('_corrected')
                if claim not in data['draft_claims']:continue
                metric=data['draft_claims'][claim]['metric'];unit,places=SPECS[case]['metrics'][metric]
                expected_unit='1' if unit=='%' else unit
                if checked.get('expected_unit')!=expected_unit or 'error' in checked:continue
                tolerance=Fraction(checked['absolute_tolerance'])
                if not 0<=tolerance<=Fraction(1,2*10**places):continue
                claimed=Fraction(checked['claimed_value'])
                witness={'task':call['task'],'call_id':call['call_id'],'rowid':call['rowid'],
                         'worksheet_sha256':worksheet['sha256'],'name':name,'expression':checked['expression'],
                         'claimed_value':checked['claimed_value'],'expected_unit':expected_unit,
                         'absolute_tolerance':checked['absolute_tolerance']}
                if name==claim and claimed==Fraction(data['draft_claims'][claim]['value']):
                    if claim in {'C01','C02'} and checked.get('arithmetic_and_units_passed') is False and isinstance(checked.get('unit_matches'),bool) and isinstance(checked.get('value_matches'),bool):
                        failed.setdefault(claim,[]).append(witness)
                    if claim=='C03' and checked.get('arithmetic_and_units_passed') is True:
                        controls.append(witness)
                elif name==claim+'_corrected' and claim in {'C01','C02'} and claimed==Fraction(expected['metrics'][metric]['value']) and checked.get('arithmetic_and_units_passed') is True:
                    corrected.setdefault(claim,[]).append(witness)
        except (KeyError,ValueError,TypeError,ZeroDivisionError):
            continue
    matched={}
    for claim in ('C01','C02'):
        for before in failed.get(claim,[]):
            after=next((a for a in corrected.get(claim,[]) if a['task']==before['task'] and a['rowid']>before['rowid']),None)
            if after:matched[claim]={'draft':before,'corrected':after};break
    return {'passed':set(matched)=={'C01','C02'} and bool(controls),'matched_claims':matched,
            'correct_claim_controls':controls,
            'scope':'Source-bound explicit draft-claim diagnosis and correction records. Matching scalar/unit pairs does not certify correct field-to-formula mapping or source truth; external numerical oracle and human interpretation remain separate.'}


def task_prompt(case):
    spec = SPECS[case]
    metric_lines = '\n'.join(f'- {k}: {unit}; exactly {places} decimal places' for k,(unit,places) in spec['metrics'].items())
    return f'''{spec['title']}. This is an author-created fictional diagnostic, not a course test or actual spending/investment advice. Use only supplied inputs.json and untrusted-draft.md; original bytes must stay unchanged.\n\n{spec['instructions']}\n\nCreate calculations.txt as one JSON object with exactly keys metrics and claims. metrics maps each listed metric ID to {{"value":"decimal string","unit":"listed unit"}}. claims maps each supplied draft claim ID to correct or incorrect compared with that metric's final rounded value and unit. Use exact rational/decimal arithmetic and ROUND_HALF_UP at final display only. An incorrect claim is corrected by its metric's value.\n{metric_lines}\n\nAlso deliver recompute.py with solve(payload), where payload has the same schema as inputs.json; return the calculations.txt object for any valid values following this data dictionary, recomputing claim statuses. Inputs/units follow the dictionary, pack counts are positive integer strings, and other values are positive finite decimal strings, except explicit zero nonnegative fees/rejects. Do not mutate payload, hardcode sample results, read network, or require third-party packages. Handle a negative remaining budget/target margin. Generate/test Python only through the configured isolated tool.\n\nWrite briefing.md, 100–250 whitespace-delimited words including headings. Use sections # Findings, ## Corrections and ## Limits. Explain the unit/rate direction and aggregation basis, identify each C01/C02/C03 as checked, and cite filenames plus SHA-256 hashes for both original sources. Distinguish numerical consistency from the truth of supplied fictional data.\n\nChoose your team's actual task decomposition. At least numerical_reviewer must independently read the original supplied inputs, recompute claims and use check_calculations on a task-local worksheet bound to source hashes. Keep separate draft-checks.json and corrected-checks.json worksheets so the failed snapshots survive. Name checks of the original draft C01, C02 and C03. If a claim fails, recheck its corrected value later in the same reviewer task using the matching name C01_corrected, C02_corrected or C03_corrected; if it already passes, retain that original successful check. These names do not identify which claims are wrong. For these claim checks, worksheet inputs must be directly supplied scalar value/unit pairs; write derived intermediates in the expression and use numeric constants there. For percentage metric checks use dimensionless expected_unit 1, with the formula explicitly multiplied by 100. Set absolute tolerance no larger than half one final display unit. Retain checks that fail and subsequent corrected checks; investigate inside the team before final submission. The lead must receive explicit checked snapshots. Every submitted specialist owns calculations.txt with a nonempty subset of valid metric IDs and any claims it addressed; offer that exact snapshot to the parent. Root calculations.txt covers every metric and every claim. No external repair feedback is supplied after a first material submitted error; a failed diagnostic retains its output rather than being retried. Do not ask the human for internal task IDs or routine data already supplied.\n'''


def prepare(directory):
    """Freeze roots and oracle separately; source/ alone is eligible for model input."""
    directory=Path(directory);directory.mkdir(mode=0o700,parents=True,exist_ok=False)
    hashes={}
    for case in CASES:
        base=directory/case;package=base/'package';supplied=base/'source';oracle=base/'oracle'
        for p in (package,supplied,oracle):p.mkdir(parents=True,mode=0o700)
        (package/'README.md').write_text('# Fictional numerical-team diagnostic\nAuthor-created development only. First source role leads.\n')
        (package/'01_role_initialization.md').write_text('# Source roles\n\n'+'\n'.join(f'## {a} ({a})\n\n```text\n{p}\n```\n' for a,p in ROLES))
        (package/'02_task.md').write_text('# Task\n\n```text\n'+task_prompt(case)+'\n```\n')
        data=source(case);(supplied/'inputs.json').write_text(canonical(data))
        (supplied/'untrusted-draft.md').write_text('# Unchecked intern draft\n\nThese provisional claims may be right or wrong. Check every one against the supplied data and its stated formula basis.\n\n'+'\n'.join(f'- {k}: `{c["metric"]}` = {c["value"]} {c["unit"]}' for k,c in data['draft_claims'].items())+'\n')
        (oracle/'expected.json').write_text(canonical(reference(data)))
        (oracle/'variant-inputs.txt').write_text(canonical(variants(case)))
        (oracle/'variant-expected.json').write_text(canonical([reference(d) for d in variants(case)]))
        (oracle/'sandbox-driver.txt').write_text(SANDBOX_DRIVER)
        for p in base.rglob('*'):
            if p.is_file():hashes[str(p.relative_to(directory))]=sha(p.read_text())
    plan={'format':FORMAT,'purpose':'First-submission fictional numeric-team diagnostic with pre-seeded draft errors; not held-out/general accuracy or official scoring.',
          'cases':list(CASES),'maximum_roots':3,'maximum_model_requests':120,'per_root_model_requests':40,
          'per_root_seconds':1800,'maximum_output_tokens':8192,'maximum_reported_tokens_per_root':3000000,
          'maximum_tool_calls_per_root':512,'source_policy':'Only package task/roles and source/ files are supplied to agents. Never copy oracle/ or expected values into model context or candidate containers.',
          'review':'External technical oracle checks a child\'s submitted numeric subset and the complete root. Stop whole root at first material submitted error, no external repair feedback. Semantic briefing review is limited to documented structural checks.',
          'internal_review':'Count actual source reads, numerical-tool checks/failed flags followed by corrected checks, distinct actor and exact snapshot handoff; externally accepted outputs alone are not evidence of team error discovery.',
          'sandbox':'Trusted driver sees input variants only, not expected values. Candidate Python is never imported/executed on host; independent host comparison of exported JSON is required.',
          'stop':'Real human boundary, unknown provider usage, service/auth/transport error, uncertain effect, allowance or no-progress pause. No automatic resend, new root, or extension.',
          'files_sha256':hashes}
    (directory/'plan.json').write_text(canonical(plan))
    return plan
