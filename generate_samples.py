"""Rebuild fictional demonstration inputs and actual service-generated outputs."""
from pathlib import Path
from io import BytesIO
import json
import pandas as pd
import pymupdf
from toolkit.tabular import read_table, merge_tables, clean_table, export_csv, export_excel, columns
from toolkit.pdf import extract_pdf
from toolkit.files import plan_files, build_zip, zip_outputs

ROOT=Path(__file__).parent/'samples'

def generate(destination=None):
    base=Path(destination) if destination is not None else ROOT
    inputs=base/'input';outputs=base/'output'
    inputs.mkdir(parents=True,exist_ok=True);outputs.mkdir(parents=True,exist_ok=True)
    customers=['陳怡君 / Ivy Chen','林志明 / Jason Lin','王雅婷 / Tina Wang','張家豪 / Kevin Chang','黃美玲 / May Huang','David Chen','Lily Wu','王建國 / Peter Wang']
    products=['茶葉禮盒','Cloud migration','Industrial sensor','咖啡豆','Data platform support','鳳梨酥禮盒','API integration','Office supplies']
    rows=[]
    for i in range(1,19):
        rows.append([f'{100+i:05d}',f'2026-01-{(i%28)+1:02d}',f' {customers[(i-1)%len(customers)]} ',['Shopify','官網'][i%2],['台北','新竹','台中','高雄'][i%4],products[(i-1)%len(products)],f'{780+i*137}.00','已出貨' if i%3 else '處理中'])
    rows += [rows[3].copy(),rows[8].copy(),[None]*8,[None]*8]
    header=[' Order ID ',' Order Date ',' Customer Name ',' Channel ',' Region ',' Product ',' Amount ',' Status ']
    jan=pd.DataFrame(rows,columns=header)
    febrows=[]
    for i in range(19,36):
        febrows.append([f'{100+i:05d}',f'2026-02-{(i%28)+1:02d}',customers[(i-1)%len(customers)],'Shopee' if i%2 else 'B2B', ['台北','新竹','台南','Singapore'][i%4],products[(i-1)%len(products)],f'{990+i*119}.00','完成' if i%3 else '處理中'])
    febrows[5][2]=None; febrows[12][6]=None; febrows.append(febrows[4].copy())
    feb=pd.DataFrame(febrows,columns=['訂單編號','日期','客戶名稱','通路','地區','商品','Total','狀態'])
    (inputs/'sales_january.csv').write_bytes(jan.to_csv(index=False).encode('utf-8-sig'))
    (inputs/'sales_february.xlsx').write_bytes(export_excel(feb))
    accounts=[]
    for i in range(1,21): accounts.append({'customer_id':f'C{i:03d}','name':customers[(i-1)%len(customers)],'city':['台北','新竹','台中','高雄','Singapore','Hong Kong','Tokyo'][i%7],'tier':['Standard','Gold','VIP','B2B'][i%4],'country':['Taiwan','Taiwan','Taiwan','Taiwan','Singapore','Hong Kong','Japan'][i%7]})
    (inputs/'customers.json').write_text(json.dumps(accounts,indent=2,ensure_ascii=False))
    (inputs/'unsupported_nested.json').write_text('{"customers": [{"name": "Example"}]}')
    (inputs/'malformed.csv').write_text('id,name\n1,Alice,unexpected\n')
    doc=pymupdf.open();p=doc.new_page(width=500,height=400)
    p.insert_text((40,40),'FICTIONAL INVOICE - DEMO ONLY',fontsize=14)
    p.insert_text((40,65),'Vendor: Formosa Digital Solutions Ltd. | Invoice No: INV-2026-0418',fontsize=10)
    p.insert_text((40,82),'Date: 2026-03-15 | Tax ID / 統一編號: 83492015',fontsize=10)
    xs=[40,240,330,430];ys=[112,142,172,202]
    for x in xs:p.draw_line((x,ys[0]),(x,ys[-1]))
    for y in ys:p.draw_line((xs[0],y),(xs[-1],y))
    for row,values in enumerate([['Service','Qty','Amount'],['Data cleanup','1','38,500'],['Report export','1','10,000']]):
        for col,value in enumerate(values):p.insert_text((xs[col]+8,ys[row]+20),value,fontsize=10)
    p.insert_text((40,235),'Total: TWD 48,500',fontsize=12)
    doc.save(inputs/'fictional_invoice.pdf')
    # A raster-only copy demonstrates OCR warnings without needing an OCR engine.
    pix=p.get_pixmap();scan=pymupdf.open();sp=scan.new_page(width=500,height=400)
    sp.insert_image(sp.rect,stream=pix.tobytes('png'));scan.save(inputs/'scanned_invoice.pdf');scan.close();doc.close()
    frames=[]
    for n in ['sales_january.csv','sales_february.xlsx']:
        f=read_table(n,(inputs/n).read_bytes());f.columns=columns(f.columns);frames.append(f)
    from toolkit.tabular import align_and_merge_tables, suggest_column_mapping
    cleaned,summary=clean_table(align_and_merge_tables(frames,suggest_column_mapping(frames)))
    (outputs/'cleaned_sales.csv').write_bytes(export_csv(cleaned));(outputs/'cleaned_sales.xlsx').write_bytes(export_excel(cleaned))
    (outputs/'cleaning_summary.json').write_text(json.dumps(summary,indent=2))
    customers=read_table('customers.json',(inputs/'customers.json').read_bytes())
    (outputs/'converted_customers.csv').write_bytes(export_csv(customers))
    (outputs/'converted_customers.xlsx').write_bytes(export_excel(customers))
    pdf=extract_pdf('fictional_invoice.pdf',(inputs/'fictional_invoice.pdf').read_bytes())
    (outputs/'pdf_text.txt').write_text('\n'.join(pdf.pages['text']))
    tables={name+'.csv':export_csv(df) for name,df in pdf.tables}
    if tables:(outputs/'pdf_tables.zip').write_bytes(zip_outputs(tables))
    files=[(n,(inputs/n).read_bytes()) for n in ['sales_january.csv','fictional_invoice.pdf','customers.json']]
    plan=plan_files(files,prefix='client_',numbered=True,organize='extension')
    (outputs/'organized_files.zip').write_bytes(build_zip(files,plan))
    (outputs/'pdf_extraction_summary.json').write_text(json.dumps({'pages':len(pdf.pages),'tables':len(pdf.tables),'warnings':pdf.warnings},indent=2))
    print(f'Generated fictional inputs and verified-path outputs in {base}')

if __name__=='__main__':generate()
