"""Full independent axis audit plus exact source sample-text validator bindings."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path

import validate_google_fonts_glossary_axis_controls as base
from validate_google_fonts_glossary_axis_controls_table_spacing_source import body_parts
from validate_google_fonts_glossary_axis_caption_staged_targets import caption_targets


def validate(output):
    m=json.loads((output/'manifest.json').read_bytes());p=json.loads((base.ROOT/m['plan']).read_bytes())
    digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    for spec in p['caption_metadata_targets'].values():
        if spec['review_state_before_current_PR']=='new_source_only_metadata_independently_validated_for_same_current_PR':
            file=base.ROOT/spec['independent_validation'];assert digest(file)==spec['independent_validation_sha256'];proof=json.loads(file.read_bytes())
            assert proof['validator_sample_text_entrypoint_sha256']==digest(base.ROOT/'scripts/validate_source_font_metadata_sample_text.py')
            assert proof['actual_independent_sample_text_helper_sha256']==digest(base.ROOT/'scripts/google_fonts_family_sample_text.py')
            assert proof['source_sample_text_strings_classifications_minisite_and_explicit_registry_overrides_preserved_without_execution_or_native_inference'] is True
    base.body_parts=body_parts;base.caption_targets=caption_targets;result=base.validate(output)
    result.update(validator_rotation_time_entrypoint_sha256=digest(Path(__file__)),validator_actual_table_source_sha256=digest(base.ROOT/'scripts/validate_google_fonts_glossary_axis_controls_table_spacing_source.py'),validator_actual_staged_target_sha256=digest(base.ROOT/'scripts/validate_google_fonts_glossary_axis_caption_staged_targets.py'),source_only_sample_text_metadata_extension_hashes_independently_verified=True)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    with (base.ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output);raw=(json.dumps(result,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
        print(json.dumps(result))
