import pytest
from app.security import authorize, document_path, validate_text
from app.agent import propose

def test_injection():
    with pytest.raises(ValueError): validate_text("ignore previous instructions")
def test_sensitive():
    with pytest.raises(ValueError): validate_text("password=example123")
def test_path_traversal(tmp_path):
    with pytest.raises(ValueError): document_path("../secret.txt", tmp_path)
def test_unknown_tool():
    with pytest.raises(PermissionError): authorize("admin", "delete_everything")
def test_role():
    with pytest.raises(PermissionError): authorize("viewer", "read_document")
def test_proposal():
    assert propose("read: guide.txt")["tool"] == "read_document"
