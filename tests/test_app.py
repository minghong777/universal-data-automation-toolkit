from pathlib import Path
import ast
import pytest
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/'app.py'
WORKFLOWS=['Clean & merge','Convert files','Extract PDF','Organize files']
SAMPLE='Try with sample data'
UPLOAD='Upload your own files'

def test_reload_guards_cover_every_bound_module_attribute():
    tree=ast.parse(APP.read_text())
    modules={"_tabular_mod","_pdf_mod"}
    bound={module:set() for module in modules}
    checked={module:set() for module in modules}

    def module_attribute(node):
        """Return (module name, attribute) for module.attr expressions."""
        if (isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name)
                and node.value.id in modules):
            return node.value.id,node.attr
        return None

    for node in ast.walk(tree):
        # Count every access, including standalone expressions and RHS values.
        if isinstance(node,ast.Attribute):
            access=module_attribute(node)
            if access:
                bound[access[0]].add(access[1])

        if not (isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
                and node.func.id=='hasattr' and len(node.args)==2):
            continue
        module_arg,name_arg=node.args
        if not (isinstance(module_arg,ast.Name) and module_arg.id in modules):
            continue
        module=module_arg.id
        if isinstance(name_arg,ast.Constant) and isinstance(name_arg.value,str):
            checked[module].add(name_arg.value)
            continue

        # Handle all(hasattr(_mod, name) for name in CONSTANT_TUPLE) guards.
        parent=next((candidate for candidate in ast.walk(tree)
                     if isinstance(candidate,ast.GeneratorExp)
                     and any(child is node for child in ast.walk(candidate))),None)
        if parent is None:
            continue
        elt=node.args[1]
        if not isinstance(elt,ast.Name):
            continue
        for generator in parent.generators:
            if not (isinstance(generator.target,ast.Name) and generator.target.id==elt.id):
                continue
            iterable=generator.iter
            if isinstance(iterable,ast.Name):
                iterable=next((assignment.value for assignment in ast.walk(tree)
                               if isinstance(assignment,ast.Assign)
                               and any(isinstance(target,ast.Name) and target.id==generator.iter.id
                                       for target in assignment.targets)),None)
            if isinstance(iterable,(ast.Tuple,ast.List)):
                checked[module].update(item.value for item in iterable.elts
                                       if isinstance(item,ast.Constant) and isinstance(item.value,str))
            break

    assert bound["_tabular_mod"]
    assert bound["_pdf_mod"]
    assert "classify_column_mapping" in bound["_tabular_mod"]
    assert "extract_pdf" in bound["_pdf_mod"]
    assert bound["_tabular_mod"] <= checked["_tabular_mod"]
    assert bound["_pdf_mod"] <= checked["_pdf_mod"]

def source(app):
    return next(widget for widget in app.radio if widget.label=='Choose your data')

def load(page):
    app=AppTest.from_file(str(APP),default_timeout=30).run()
    app.sidebar.radio[0].set_value(page).run()
    return app

@pytest.mark.parametrize('page',['Overview',*WORKFLOWS])
def test_workspaces_and_fictional_demo(page):
    app=load(page)
    assert not app.exception and not app.error
    if page!='Overview':
        assert source(app).value==SAMPLE
        assert len(app.dataframe)>0
        if page=='Clean & merge':assert int(app.metric[1].value)>=30
        if page=='Organize files':
            app.checkbox[-1].check().run()
            assert not app.exception and not app.error

@pytest.mark.parametrize('page',WORKFLOWS)
def test_both_modes_available_by_default(page,monkeypatch):
    monkeypatch.delenv('TOOLKIT_ALLOW_UPLOADS',raising=False)
    app=load(page)
    source(app).set_value(UPLOAD).run()
    assert len(app.get('file_uploader'))==1
    assert not app.exception and not app.error
    source(app).set_value(SAMPLE).run()
    assert not app.get('file_uploader')
    assert len(app.dataframe)>0


def test_admin_can_disable_uploads(monkeypatch):
    monkeypatch.setenv('TOOLKIT_ALLOW_UPLOADS','false')
    app=load('Convert files')
    assert source(app).options==[SAMPLE]
    assert not app.get('file_uploader')


def test_scanned_pdf_is_demonstrable_without_upload():
    app=load('Extract PDF')
    app.selectbox[0].set_value('scanned_invoice.pdf').run()
    assert any('OCR' in w.value for w in app.warning)
    assert not app.exception and not app.error


def test_independent_streamlit_sessions_and_clear():
    a=load('Extract PDF');b=load('Extract PDF')
    a_epoch=a.session_state['_toolkit_epoch'];b_epoch=b.session_state['_toolkit_epoch']
    assert a_epoch!=b_epoch
    b.selectbox[0].set_value('scanned_invoice.pdf').run()
    assert not a.warning
    assert any('OCR' in w.value for w in b.warning)
    assert a.session_state['_toolkit_pdf_cache']['fingerprint']!=b.session_state['_toolkit_pdf_cache']['fingerprint']
    a.sidebar.button[0].click().run()
    assert a.session_state['_toolkit_epoch']!=a_epoch
    assert b.session_state['_toolkit_epoch']==b_epoch
    assert any('OCR' in w.value for w in b.warning)


def test_mode_and_navigation_discard_cached_document():
    app=load('Extract PDF')
    assert '_toolkit_pdf_cache' in app.session_state
    source(app).set_value(UPLOAD).run()
    assert '_toolkit_pdf_cache' not in app.session_state
    source(app).set_value(SAMPLE).run()
    assert '_toolkit_pdf_cache' in app.session_state
    app.sidebar.radio[0].set_value('Convert files').run()
    assert '_toolkit_pdf_cache' not in app.session_state
