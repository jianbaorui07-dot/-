"""Reuse complete axis distillation while binding the reviewed sample-text metadata audit extension."""
import argparse
import fcntl
import json
from pathlib import Path

import distill_google_fonts_glossary_axis_controls as base
from google_fonts_glossary_axis_controls_table_spacing_source import checked_body_parts
from google_fonts_glossary_axis_caption_staged_targets import caption_targets
from distill_rico_annotation_metadata import sha


def build(plan, output):
    p=json.loads(plan.read_bytes())
    for spec in p['caption_metadata_targets'].values():
        if spec['review_state_before_current_PR']=='new_source_only_metadata_independently_validated_for_same_current_PR':
            proof=json.loads((base.ROOT/spec['independent_validation']).read_bytes())
            assert sha((base.ROOT/spec['independent_validation']).read_bytes())==spec['independent_validation_sha256']
            assert proof['validator_sample_text_entrypoint_sha256']==sha((base.ROOT/'scripts/validate_source_font_metadata_sample_text.py').read_bytes())
            assert proof['actual_independent_sample_text_helper_sha256']==sha((base.ROOT/'scripts/google_fonts_family_sample_text.py').read_bytes())
            assert proof['source_sample_text_strings_classifications_minisite_and_explicit_registry_overrides_preserved_without_execution_or_native_inference'] is True
    base.checked_body_parts=checked_body_parts
    base.caption_targets=caption_targets
    base.SCRIPTS=[*base.SCRIPTS,Path(__file__).name,'google_fonts_glossary_axis_controls_table_spacing_source.py','google_fonts_glossary_axis_caption_staged_targets.py','validate_source_font_metadata_sample_text.py','google_fonts_family_sample_text.py']
    return base.build(plan,output)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    with (base.ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
