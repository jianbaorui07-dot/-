"""Project only selected original source rows; no legacy context or global index regeneration."""
from distill_rico_annotation_metadata import digest, rico_key
from distill_rico_train_context import geometry_flags


def project_row(spec, source_row, raw, task_ids):
    key = spec['key']; path = spec['annotation_path']; rid = rico_key(raw['screen_id'])
    screen = key == 'screen-annotation-train'
    if screen:
        if set(raw) != {'screen_id', 'screen_annotation'} or type(raw['screen_annotation']) is not str:
            raise ValueError('Original serialized annotation schema differs')
        indexes = None
    else:
        if set(raw) != {'screen_id', 'screen_elements'} or type(raw['screen_elements']) is not list:
            raise ValueError('Original region annotation schema differs')
        indexes = []; first = {}
        for i, element in enumerate(raw['screen_elements']):
            flags = geometry_flags(element); h = digest(element)
            indexes.append({'source_list_index': i, 'source_element_sha256': h,
                            'geometry_flags': flags, 'duplicate_of_first_source_index': first.get(h)})
            first.setdefault(h, i)
    train = key in ('screen-annotation-train', 'rico-semantics-train')
    if not train and key not in ('rico-grouping-val', 'rico-grouping-test', 'rico-iconnet-val', 'rico-iconnet-test'):
        raise ValueError('Source/task/split is outside the fixed cached scope')
    namespace = 'rico-train-context-' if train else 'rico-grouping-context-' if 'grouping' in key else 'rico-iconnet-context-'
    split = 'train' if train else key.rsplit('-', 1)[1]; h = digest(raw)
    row = {'sample_id': namespace + digest([spec['repo'], spec['revision'], path, source_row, rid, h])[:24],
           'rico_id': rid, 'source_row': source_row, 'source_row_sha256': h, 'source_original': raw,
           'official_source_split': split, 'annotation_data_license': spec['data_license'],
           'existing_uicrit_source_task_ids': list(task_ids), 'source_list_position_is_visual_order': False,
           'uicrit_split_reassigned_from_context': False, 'visual_context_available': False,
           'image_conditioned_training_ready': False, 'independent_authorship_verification': False, 'new_human_preference_vote': False}
    if train:
        row.update({'semantic_element_index': indexes,
                    'empty_semantic_screen_retained': not indexes if indexes is not None else None,
                    'serialized_screen_annotation_grammar_or_units_inferred': False})
    else:
        row.update({'source_element_index': indexes, 'empty_screen_retained': not indexes,
                    'explicit_source_element_pairing_fields_available': False})
        row['group_membership_or_control_label_pairings_inferred' if 'grouping' in key else 'semantic_function_inferred_from_icon_label_name'] = False
    return row
