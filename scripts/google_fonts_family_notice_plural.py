"""Complete singular/plural original OFL copyright/RFN prefixes; all source text stays inert."""
import re
from distill_uswds_type_spacing import span
from google_fonts_family_metadata_C_strings import literal_metadata_fields, select_resolutions


def complete_copyright_prefix(text):
    match=re.search(r'\r?\n[ \t]*\r?\n',text)
    if match is None:raise ValueError('Require the complete copyright paragraph before the OFL grant')
    prefix=text[:match.start()];lines=prefix.splitlines()
    if not lines or not lines[0].startswith('Copyright') or any(not line.startswith(('Copyright','with Reserved Font Name ','with Reserved Font Names ')) for line in lines):
        raise ValueError('Unreviewed complete original notice copyright/reserved-name prefix')
    if any('Reserved Font Name' in line for line in lines) and len(lines)>1 and not lines[-1].startswith(('with Reserved Font Name ','with Reserved Font Names ')):
        raise ValueError('Keep the exact original reserved-name line as part of the copyright prefix')
    return {'notice_copyright_prefix_original':prefix,'notice_copyright_prefix_span':span(text,0,match.start()),
        'notice_original_line_ending_counts':{'crlf':text.count('\r\n'),'bare_lf':text.count('\n')-text.count('\r\n'),'bare_cr':text.count('\r')-text.count('\r\n')}}
