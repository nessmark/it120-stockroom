from playwright.sync_api import sync_playwright
import subprocess as sp,os
os.environ.update(COMPOSE_PROJECT_NAME='it120uitest'+str(os.getpid()),WEB_PORT='8122')
def compose(*args):
    sp.run(['docker','compose',*args],check=True)
try:
    compose('up','-d','--wait')
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        page=b.new_page(viewport={'width':390,'height':840})
        page.set_default_timeout(3500)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        page.goto('http://127.0.0.1:8122')
        page.click('text=Add item')
        page.fill('[name=name]','USB hub')
        page.fill('[name=quantity]','5')
        page.fill('[name=minimum]','3')
        page.click('text=Save changes')
        page.wait_for_selector('td:has-text("USB hub")')
        page.click('text=Edit')
        page.fill('[name=name]','Powered hub')
        page.click('text=Save changes')
        page.wait_for_selector('td:has-text("Powered hub")')
        page.select_option('#filter','Low stock')
        assert page.is_visible('#empty')
        page.select_option('#filter','')
        for action,n,expected in [('issue',2,'Low stock'),('receive',4,'In stock'),('issue',7,'Out of stock')]:
            page.click('text=Adjust')
            page.select_option('#direction',action)
            page.fill('[name=units]',str(n))
            page.click('text=Save changes')
            page.wait_for_selector('td:has-text("'+expected+'")')
        page.click('text=Edit')
        page.on('dialog', lambda d:d.accept())
        page.click('#remove')
        page.wait_for_selector('#empty')
        page.click('text=Activity')
        assert page.locator('tbody tr').count()==4
        assert not errors,errors
        print('Mobile Chrome viewport CRUD, filter, status transitions and retained history passed')
        b.close()
finally:
    compose('down','-v')
