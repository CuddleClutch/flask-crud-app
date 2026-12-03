def test_index_empty(client):
    resp = client.get('/')
    assert resp.status_code == 200


def test_add_item(client):
    resp = client.post('/add', data={
        'name': 'Widget',
        'description': 'A thing',
        'category': 'Tools',
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert b'Widget' in resp.data


def test_add_validation_requires_name(client):
    resp = client.post('/add', data={'name': '', 'description': 'x', 'category': ''})
    assert resp.status_code == 200
    assert b'Widget' not in resp.data
    list_resp = client.get('/')
    assert b'<td' not in list_resp.data or b'Widget' not in list_resp.data


def test_edit_item(client):
    client.post('/add', data={'name': 'Old', 'description': 'd', 'category': 'A'})
    resp = client.post('/edit/1', data={
        'name': 'New',
        'description': 'd2',
        'category': 'B',
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert b'New' in resp.data
    assert b'Old' not in resp.data


def test_edit_missing_item(client):
    resp = client.post('/edit/999', data={
        'name': 'x', 'description': '', 'category': '',
    }, follow_redirects=True)
    assert resp.status_code == 200


def test_delete_item(client):
    client.post('/add', data={'name': 'ToDelete', 'description': '', 'category': ''})
    resp = client.post('/delete/1', follow_redirects=True)
    assert resp.status_code == 200
    assert b'ToDelete' not in resp.data


def test_search_filter(client):
    client.post('/add', data={'name': 'Apple', 'description': 'red fruit', 'category': 'Food'})
    client.post('/add', data={'name': 'Hammer', 'description': 'tool', 'category': 'Tools'})

    resp = client.get('/?q=Apple')
    assert b'Apple' in resp.data
    assert b'Hammer' not in resp.data

    resp = client.get('/?category=Tools')
    assert b'Hammer' in resp.data
    assert b'Apple' not in resp.data

    resp = client.get('/?q=fruit')
    assert b'Apple' in resp.data
    assert b'Hammer' not in resp.data
