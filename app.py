"""Run with: streamlit run app.py. No uploaded data is stored globally."""
from pathlib import Path
import importlib
import hashlib
import os
import pandas as pd
import streamlit as st
from toolkit.safety import ValidationError, validate_batch
import toolkit.tabular as _tabular_mod
_TABULAR_REQUIRED = (
    'read_table', 'read_table_with_meta', 'sheet_names', 'columns', 'merge_tables',
    'align_and_merge_tables', 'suggest_column_mapping', 'classify_column_mapping',
    'display_column_label', 'data_quality_report', 'clean_table', 'profile',
    'filter_sort', 'export_csv', 'export_excel',
)
if not all(hasattr(_tabular_mod, name) for name in _TABULAR_REQUIRED):
    _tabular_mod = importlib.reload(_tabular_mod)
import toolkit.pdf as _pdf_mod
_PDF_REQUIRED = ('extract_pdf', 'preview_pdf', 'extract_invoice_fields')
if not all(hasattr(_pdf_mod, name) for name in _PDF_REQUIRED):
    _pdf_mod = importlib.reload(_pdf_mod)
read_table = _tabular_mod.read_table
read_table_with_meta = _tabular_mod.read_table_with_meta
sheet_names = _tabular_mod.sheet_names
columns = _tabular_mod.columns
merge_tables = _tabular_mod.merge_tables
align_and_merge_tables = _tabular_mod.align_and_merge_tables
suggest_column_mapping = _tabular_mod.suggest_column_mapping
classify_column_mapping = _tabular_mod.classify_column_mapping
display_column_label = _tabular_mod.display_column_label
data_quality_report = _tabular_mod.data_quality_report
clean_table = _tabular_mod.clean_table
profile = _tabular_mod.profile
filter_sort = _tabular_mod.filter_sort
export_csv = _tabular_mod.export_csv
export_excel = _tabular_mod.export_excel
extract_pdf = _pdf_mod.extract_pdf
preview_pdf = _pdf_mod.preview_pdf
from toolkit.files import plan_files, build_zip, zip_outputs
from toolkit.downloads import download_markup, image_markup
from toolkit.session import session_epoch, clear_session, clear_results, pdf_result

ROOT = Path(__file__).parent
# Both modes are available by default, including on Community Cloud.
# An owner can disable uploads explicitly as an operational kill switch.
ALLOW_UPLOADS = os.environ.get('TOOLKIT_ALLOW_UPLOADS', 'true').lower() == 'true'
SAMPLE = 'Try with sample data'
UPLOAD = 'Upload your own files'
st.set_page_config(page_title='Universal Data Automation Toolkit', page_icon='📁', layout='wide')
st.markdown('''<style>
.block-container {max-width:1200px;padding-top:2.5rem;}
h1 {letter-spacing:-0.04em;} [data-testid="stMetric"] {background:white;border:1px solid #dce5ed;border-radius:12px;padding:16px;}
a.toolkit-download {display:inline-block;background:#167D8D;color:white!important;text-decoration:none;padding:0.65rem 1rem;border-radius:8px;margin:0.3rem 0;}
</style>''', unsafe_allow_html=True)

def reset_session():
    clear_session(st.session_state)

def reset_results():
    clear_results(st.session_state)

st.sidebar.title('Data Automation')
st.sidebar.caption('Practical tools for everyday file work')
page = st.sidebar.radio('Workspace', ['Overview', 'Clean & merge', 'Convert files', 'Extract PDF', 'Organize files'], key='workspace', on_change=reset_session)
epoch = session_epoch(st.session_state)
st.sidebar.divider()
st.sidebar.button('Clear my session', on_click=reset_session, help='Remove this session’s upload/result references and reset file controls. Downloaded files cannot be deleted by the app.')
st.sidebar.caption('10 MiB/file · 30 MiB/batch · 30 files\nOriginal files remain unchanged.')
with st.sidebar.expander('How your files are handled'):
    st.write('Uploads travel to this server. The app processes them in session memory, without saving client files to a database or shared output folder. Use non-sensitive files only.')
    st.write('Clearing the session removes app references and resets file controls. Framework buffers and temporary resources follow their own cleanup lifecycle; instant secure erasure is not guaranteed.')
    st.write('Downloaded files and browser memory remain under your control. This public demo has no client login or malware sandbox.')
st.title(page if page != 'Overview' else 'Universal Data Automation Toolkit')
st.caption('Choose your files, review the changes, and download the result.')

def source_mode(workflow):
    options = [SAMPLE, UPLOAD] if ALLOW_UPLOADS else [SAMPLE]
    selected = st.radio('Choose your data', options, horizontal=True, key=f'source_{workflow}_{epoch}', on_change=reset_results)
    if not ALLOW_UPLOADS:
        st.info('The owner has temporarily disabled uploads. Fictional samples remain available.')
    if selected == UPLOAD:
        st.info('Use non-sensitive test files. Uploaded contents are sent to this server for processing. Do not upload passwords, account keys, financial records or confidential customer data.')
    return selected == SAMPLE

def uploads(label, types=None, multiple=False, key='upload'):
    if not ALLOW_UPLOADS:
        raise ValidationError('Uploads are temporarily disabled.')
    formats = ', '.join(t.upper() for t in types) if types else 'Any file type, for renaming only; contents are not executed or extracted'
    st.caption(f'Supported: {formats}. Up to 10 MiB per file; 30 MiB and 30 files per batch.')
    return st.file_uploader(label, type=types, accept_multiple_files=multiple, max_upload_size=10, key=f'upload_{key}_{epoch}', on_change=reset_results)

def pairs(items):
    data = [(f.name, f.getvalue()) for f in items]
    validate_batch(data)
    return data

def download(label, data, filename, mime):
    # Inline URI belongs to this rendered session; no shared media-file endpoint.
    st.markdown(download_markup(label, data, filename, mime), unsafe_allow_html=True)

def display_frame(df):
    return df.astype(object).where(df.notna(), '—')

def display_table(df):
    """Use readable labels in the UI while leaving exports untouched."""
    shown = display_frame(df).copy()
    shown.columns = [display_column_label(c) for c in shown.columns]
    return shown

def encoding_label(value):
    return {'utf-8': 'UTF-8', 'utf-8-sig': 'UTF-8-SIG', 'cp950': 'Big5 / CP950 (Traditional Chinese)'}.get(value, 'Not applicable' if value is None else str(value))

import re

def encoding_for_file(name, value):
    suffix = Path(name).suffix.lower()
    if suffix == '.xlsx': return 'Excel workbook (no text encoding)'
    if suffix == '.json': return 'JSON (UTF-8)'
    return encoding_label(value)

def downloads(df, stem='processed'):
    c1, c2 = st.columns(2)
    with c1:
        download('Download CSV', export_csv(df), stem+'.csv', 'text/csv')
    with c2:
        try:
            download('Download Excel', export_excel(df), stem+'.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        except ValidationError as error:
            st.warning(str(error))
    st.caption('CSV protects formula-like text with an apostrophe. Excel stores text literally. Downloads are generated for this browser session.')

def table(name, data, key):
    sheet = None
    if name.lower().endswith('.xlsx'):
        digest = hashlib.sha256(data).hexdigest()[:16]
        sheet = st.selectbox(f'Worksheet · {name}', sheet_names(name, data), key=f'{key}_{digest}_{epoch}')
    return read_table(name, data, sheet)

def demo_files(names):
    return [(name, (ROOT/'samples/input'/name).read_bytes()) for name in names]

def sample_downloads(files):
    formats={'.csv':'text/csv','.xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
             '.json':'application/json','.pdf':'application/pdf'}
    with st.expander('Download sample inputs to try the upload mode'):
        st.caption('Save these fictional files, then select Upload your own files to test the complete flow.')
        for name,data in files:
            download('Download sample · '+name,data,name,formats[Path(name).suffix.lower()])

try:
    if page == 'Overview':
        st.markdown('### Turn everyday files into dependable data.')
        st.write('Clean spreadsheets, convert formats, extract PDF content, or organize attachments. Every workflow lets you try fictional samples or upload your own non-sensitive files.')
        a,b,c = st.columns(3)
        a.metric('Workflows', '4'); b.metric('Mode', 'Sample / Upload'); c.metric('Paid APIs needed', '0')
        st.dataframe(pd.DataFrame([
            ['Clean & merge', 'Combine monthly exports and remove blanks or duplicates.'],
            ['Convert files', 'Convert CSV, Excel worksheets and flat JSON records.'],
            ['Extract PDF', 'Preview a PDF, extract existing text/tables and identify OCR needs.'],
            ['Organize files', 'Preview new names and folders, then download a ZIP.'],
        ], columns=['Workflow', 'What you can do']), hide_index=True, width='stretch')
        st.subheader('Quick start')
        steps = st.columns(4)
        for panel, number, title, detail in zip(steps, ['1', '2', '3', '4'], ['Pick a workflow', 'Start with samples', 'Review changes', 'Download'], ['Choose a tool on the left.', 'Sample files are ready to use.', 'Check previews and summaries.', 'Save the output to your device.']):
            panel.markdown(f'**{number}. {title}**')
            panel.caption(detail)
        st.caption('Independent portfolio demonstration. All included businesses, names and amounts are fictional. Public uploads are for non-sensitive testing only.')
    elif page == 'Clean & merge':
        st.markdown('**Step 1 · Choose data**')
        st.write('Combine exports with aligned columns. Review originals, choose cleaning options, and inspect the result before downloading.')
        demo = source_mode('clean')
        items = uploads('Choose CSV or Excel files', ['csv','xlsx'], True, 'clean') if not demo else []
        files = demo_files(['sales_january.csv','sales_february.xlsx']) if demo else pairs(items) if items else []
        if files:
            if demo:sample_downloads(files)
            loaded = [read_table_with_meta(name, data) for name,data in files]
            originals = [item[0] for item in loaded]
            st.markdown('**Step 2 · Check detected file details**')
            st.dataframe(pd.DataFrame([{'File': name, 'Format': Path(name).suffix.upper().lstrip('.'), 'Detected encoding': encoding_for_file(name,meta['encoding']), 'Rows': len(frame), 'Columns': len(frame.columns)} for (name,_),(frame,meta) in zip(files,loaded)]), hide_index=True)
            with st.expander('Original data · preview each file', expanded=True):
                for (name,_), frame in zip(files, originals):
                    st.caption(name); st.dataframe(display_table(frame.head(100)), hide_index=True)
            st.markdown('**Step 3 · Review column mapping**')
            normalize = st.checkbox('Standardize column names', True)
            auto_mapping=suggest_column_mapping(originals) if normalize else [{str(c):str(c) for c in f.columns} for f in originals]
            different_headers=len({tuple(map(str,frame.columns)) for frame in originals}) > 1
            mapping_rows=[]
            for i,((name,_),frame,suggested) in enumerate(zip(files,originals,auto_mapping)):
                for j,col in enumerate(frame.columns):
                    target=st.session_state.get(f'map_{epoch}_{i}_{j}',suggested[str(col)])
                    match=classify_column_mapping(col,target,suggested=suggested[str(col)])
                    mapping_rows.append({'File':name,'Original column':str(col),'Mapped to':target,'Match type':match})
            st.dataframe(pd.DataFrame(mapping_rows),hide_index=True)
            with st.expander('Edit mapping',expanded=different_headers):
                st.caption('Change a destination name to override the suggested mapping. Destination names must be unique within each file.')
                mappings=[]
                for i,((name,_), frame, suggested) in enumerate(zip(files,originals,auto_mapping)):
                    st.markdown(f'**{name}**')
                    edited={}
                    cols=st.columns(min(3,max(1,len(frame.columns))))
                    for j,col in enumerate(frame.columns):
                        edited[str(col)]=cols[j%len(cols)].text_input(str(col),value=suggested[str(col)],key=f'map_{epoch}_{i}_{j}')
                    mappings.append(edited)
            st.markdown('**Step 4 · Choose cleaning options**')
            frames=[]; header_changes=0
            before=align_and_merge_tables(originals,mappings)
            header_changes=sum(str(a)!=str(b) for mapping in mappings for a,b in mapping.items())
            with st.expander('Inspect duplicate input records'):
                st.dataframe(display_table(before.loc[before.duplicated(keep=False)].head(100)), hide_index=True)
            a,b,c=st.columns(3)
            trim=a.checkbox('Trim whitespace',True); empty=b.checkbox('Remove empty rows',True); dedup=c.checkbox('Remove duplicate rows',True)
            case=st.selectbox('Text formatting',['unchanged','lower','upper','title'])
            st.caption('Text formatting affects all text columns; keep unchanged for case-sensitive IDs. Results update automatically.')
            after,summary=clean_table(before,trim=trim,text_case=case,normalize_headers=False,remove_empty=empty,deduplicate=dedup)
            summary['headers_changed']=header_changes
            with st.expander('Filter and sort'):
                a,b,c=st.columns(3)
                col=a.selectbox('Filter column',['(none)',*after.columns])
                op=b.selectbox('Condition',['contains','equals','missing','greater than','less than'])
                value=c.text_input('Filter value')
                sort=st.selectbox('Sort by',['(none)',*after.columns])
                ascending=st.checkbox('Ascending order',True)
                result=filter_sort(after,None if col=='(none)' else col,op,value,None if sort=='(none)' else sort,ascending)
                st.caption('CSV values stay as text to preserve IDs such as 001. Numeric comparisons parse values explicitly; sorting follows the stored column type.')
            a,b,c=st.columns(3)
            a.metric('Input rows',len(before)); b.metric('Result rows',len(result)); c.metric('Duplicates removed',summary['duplicate_rows_removed'])
            st.subheader('Before'); st.dataframe(display_table(before.head(100)),hide_index=True, width='stretch')
            st.subheader('After'); st.dataframe(display_table(result.head(100)),hide_index=True, width='stretch')
            st.markdown('**Step 5 · Review results and quality**')
            st.subheader('Operations summary')
            st.dataframe(pd.DataFrame([{'Metric':k.replace('_',' ').capitalize(),'Value':v} for k,v in {**summary,'rows_removed_by_filter':len(after)-len(result)}.items()]),hide_index=True)
            st.subheader('Missing values and column quality')
            p=profile(result); st.columns(3)[0].metric('Rows',p['rows']); st.columns(3)[1].metric('Missing cells',p['missing_cells']); st.columns(3)[2].metric('Columns',p['columns'])
            st.dataframe(pd.DataFrame([{'Column':k,'Missing values':v,'Fill rate':f'{(1-v/max(1,len(result))):.1%}'} for k,v in p['missing_by_column'].items()]),hide_index=True)
            st.subheader('Data quality summary')
            issues=[]
            for count,label in [(summary['duplicate_rows_removed'],'duplicate rows removed'),(summary['empty_rows_removed'],'empty rows removed'),(header_changes,'column headers renamed to a common schema')]:
                if count: issues.append(f'{count} {label}')
            remaining=[f'{k}' for k,v in p['missing_by_column'].items() if v]
            if remaining: issues.append(f"{p['missing_cells']} missing values remain in {', '.join(remaining)}")
            status='Review suggested' if p['missing_cells'] else 'Good'
            badge_color={'Good':'#16834a','Review suggested':'#a85a00'}[status]
            st.markdown(f'<span style="display:inline-block;background:{badge_color};color:white;padding:.25rem .65rem;border-radius:999px;font-weight:700">{status}</span>',unsafe_allow_html=True)
            statements=[]
            if summary['duplicate_rows_removed']: statements.append(f"Removed {summary['duplicate_rows_removed']} duplicate rows")
            if summary['empty_rows_removed']: statements.append(f"Removed {summary['empty_rows_removed']} empty rows")
            if header_changes: statements.append(f"Renamed {header_changes} column headers to one common schema")
            if remaining: statements.append(f"{p['missing_cells']} missing values remain ({', '.join(remaining)}) — review before use")
            if not statements: statements.append('No duplicate rows, empty rows or missing values remain')
            st.markdown('\n'.join(f'- {item}' for item in statements))
            comparison=pd.DataFrame([
                {'Stage':'Before cleaning','Rows':len(before),'Columns':len(before.columns),'Missing cells':int(before.isna().sum().sum()),'Duplicate rows':int(before.duplicated().sum())},
                {'Stage':'After cleaning and filter','Rows':len(result),'Columns':len(result.columns),'Missing cells':int(result.isna().sum().sum()),'Duplicate rows':int(result.duplicated().sum())},
            ])
            st.dataframe(comparison,hide_index=True)
            md_report,csv_report=data_quality_report([x[0] for x in files],[encoding_label(m['encoding']) for _,m in loaded],mappings,before,result,summary)
            st.markdown('**Step 6 · Download**')
            report_a,report_b=st.columns(2)
            with report_a: download('Download Data Quality Report · Markdown',md_report,'data_quality_report.md','text/plain')
            with report_b: download('Download Data Quality Report · CSV',csv_report,'data_quality_report.csv','text/csv')
            downloads(result,'cleaned_merged')
        else:
            st.info('Select one or more CSV/XLSX files above, or choose the sample-data mode.')
    elif page == 'Convert files':
        st.markdown('**Step 1 · Choose a file**')
        demo=source_mode('convert')
        item=uploads('Choose CSV, Excel or flat JSON', ['csv','xlsx','json'], key='convert') if not demo else None
        if demo or item:
            name,data=demo_files(['customers.json'])[0] if demo else pairs([item])[0]
            if demo:sample_downloads([(name,data)])
            df=table(name,data,'convert_sheet')
            st.subheader('Original data')
            if name.lower().endswith(('.json','.csv')):
                with st.expander('Original file contents'):
                    st.code(data.decode('utf-8-sig')[:8000],language='json' if name.endswith('.json') else None)
                    st.caption('Text preview limited to the first 8,000 characters.')
            st.dataframe(display_table(df.head(100)),hide_index=True)
            st.subheader('Export preview · CSV output')
            csv_preview=export_csv(df.head(10)).decode('utf-8-sig')
            st.code(csv_preview,language='csv')
            st.caption('First 10 rows, serialized with the same CSV export rules as the download.')
            st.success(f'{len(df):,} rows and {len(df.columns)} columns ready. Choose CSV or Excel below.')
            st.caption('Flat JSON objects need identical keys. Only the selected Excel worksheet is converted; layout and executable formulas are not preserved.')
            downloads(df,'converted')
        else:
            st.info('Select a supported file above, or choose the sample-data mode.')
    elif page == 'Extract PDF':
        st.markdown('**Step 1 · Choose a PDF**')
        st.write('Preview the document, then review the text and tables the PDF already contains. Scanned or image-only pages need OCR in a separate tool before their text can be extracted.')
        demo=source_mode('pdf')
        item=uploads('Choose a text-based PDF', ['pdf'], key='pdf') if not demo else None
        if demo or item:
            sample_name=st.selectbox('Sample PDF',['fictional_invoice.pdf','scanned_invoice.pdf']) if demo else None
            name,data=demo_files([sample_name])[0] if demo else pairs([item])[0]
            if demo:sample_downloads([(name,data)])
            digest=hashlib.sha256(data).hexdigest()
            result,preview=pdf_result(st.session_state,digest,lambda:(extract_pdf(name,data),preview_pdf(name,data)))
            with st.expander('Original PDF · first-page preview',expanded=False):
                st.markdown(image_markup(preview),unsafe_allow_html=True)
                st.caption('First-page visual preview only. Extracted results below may include additional pages.')
            for warning in result.warnings:
                st.warning(warning)
            if any(not str(text).strip() for text in result.pages['text']):
                st.info('This PDF has scanned or image-only pages. Run OCR in a separate tool, then upload the searchable PDF to extract its text.')
            st.subheader('Invoice / receipt key fields')
            field_labels={'invoice_number':'Invoice number','invoice_date':'Invoice date','total_amount':'Total amount','currency':'Currency','tax_id':'Tax ID'}
            field_rows=[{'Field':field_labels.get(k,k.replace('_',' ').title()),'Status':'Found' if v else 'Not found','Value':v or '—','How it was found':'Matched a printed label' if v else 'No matching text found'} for k,v in (result.fields or {}).items()]
            st.dataframe(pd.DataFrame(field_rows),hide_index=True)
            st.caption('Fields are matched from the PDF text layer; values are not inferred. Scanned or image-only pages need OCR in a separate tool before extraction.')
            fields_json=pd.Series(result.fields or {}).to_json(force_ascii=False,indent=2).encode('utf-8')
            fields_csv=pd.DataFrame([result.fields or {}]).to_csv(index=False,lineterminator='\n').encode('utf-8-sig')
            with st.expander('Export preview · key fields',expanded=True):
                st.code(fields_json.decode('utf-8'),language='json')
                st.dataframe(display_table(pd.DataFrame([result.fields or {}])),hide_index=True)
                x,y=st.columns(2)
                with x: download('Download key fields · JSON',fields_json,'invoice_fields.json','application/json')
                with y: download('Download key fields · CSV',fields_csv,'invoice_fields.csv','text/csv')
            st.subheader('Extracted text by page'); st.dataframe(display_table(result.pages),hide_index=True)
            text='\n\n'.join(f'--- Page {r.page} ---\n{r.text}' for r in result.pages.itertuples())
            download('Download extracted text',text.encode('utf-8'),'extracted_text.txt','text/plain')
            downloads(result.pages,'pdf_pages')
            if result.tables:
                outputs={}
                for label,df in result.tables:
                    st.subheader(label.replace('_',' ').title()); st.dataframe(display_table(df),hide_index=True)
                    outputs[label+'.csv']=export_csv(df); outputs[label+'.xlsx']=export_excel(df)
                download('Download all tables (ZIP)',zip_outputs(outputs),'pdf_tables.zip','application/zip')
                st.caption('Detected rows include possible headers. Generic column names avoid guessing.')
        else:
            reset_results()
            st.info('Select a PDF above, or choose the sample-data mode.')
    elif page == 'Organize files':
        st.markdown('**Step 1 · Choose files**')
        st.write('Create renamed copies in a new ZIP. Originals are never renamed, moved or overwritten; archives are never extracted.')
        demo=source_mode('files')
        items=uploads('Choose files to organize',multiple=True,key='files') if not demo else []
        files=demo_files(['sales_january.csv','fictional_invoice.pdf','customers.json']) if demo else pairs(items) if items else []
        if files:
            if demo:sample_downloads(files)
            st.subheader('Original files')
            st.dataframe(pd.DataFrame([{'Original name':name,'Size (bytes)':len(data)} for name,data in files]),hide_index=True)
            st.subheader('Choose naming and folder rules')
            a,b,c=st.columns(3)
            prefix=a.text_input('Add prefix',value='client_'); find=b.text_input('Find text'); replace=c.text_input('Replace with')
            numbered=st.checkbox('Add sequence numbers',True)
            organize=st.selectbox('Organize into folders',['extension','prefix rules','none'])
            rules=st.text_area('Prefix rules (first match wins)',value='sales=reports\nfictional=invoices') if organize=='prefix rules' else ''
            plan=plan_files(files,prefix,find,replace,numbered,organize,rules)
            st.subheader('Preview renamed copies · folders inside the ZIP')
            preview=pd.DataFrame([{'Original name':op.original,'New name':Path(op.destination).name,'Folder':str(Path(op.destination).parent)+'/' if '/' in op.destination else 'Top level'} for op in plan])
            st.dataframe(preview,hide_index=True)
            fingerprint=hashlib.sha256(repr(plan).encode()+b''.join(hashlib.sha256(d).digest() for _,d in files)).hexdigest()
            confirmed=st.checkbox('I have reviewed these destination filenames',key='confirm_'+fingerprint+'_'+epoch)
            if confirmed:
                download('Download organized ZIP',build_zip(files,plan),'organized_files.zip','application/zip')
            else:
                st.info('Confirm the current preview to enable the ZIP download.')
        else:
            st.info('Select files above, or choose the sample-data mode.')
except ValidationError as error:
    st.error(str(error))
except Exception:
    st.error('Processing could not complete. Check the file contents and try a smaller supported file. No original files were changed.')
