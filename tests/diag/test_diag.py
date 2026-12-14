import json
import time

from conduit.data import new_article, new_user
from conduit.settings import settings


def test_diag_loop(api):
    rows = []
    for _ in range(10):
        u = api.register_and_login(new_user(settings.password))
        slug = api.create_article(u.token, new_article()).json()["article"]["slug"]
        o = api.register_and_login(new_user(settings.password))
        p = api.update_article(o.token, slug, body="x").status
        d = api.delete_article(o.token, slug).status
        now = api.get_article(slug, u.token).status
        time.sleep(3)
        later = api.get_article(slug, u.token).status
        body = api.get_article(slug, u.token).text()[:60]
        rows.append([p, d, now, later, body])
    print("DIAG " + json.dumps(rows))
