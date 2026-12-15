"""Ejecutar con playwright y Chromium instalados."""

from playwright.sync_api import sync_playwright, expect
import os, secrets

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM") or None)

    def login(name, new=False):
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(os.getenv("BASE", "http://localhost:8080/api").removesuffix("/api"))
        if new:
            page.get_by_text("Crear cuenta", exact=True).click()
        page.locator("[name=name]").fill(name)
        page.locator("[name=password]").fill(os.environ["DEMO_PASSWORD"])
        page.get_by_text("Registrarme" if new else "Entrar", exact=True).click()
        page.locator("#q").wait_for(timeout=6000)
        return page

    a = login("demo" + secrets.token_hex(4), True)
    a.get_by_text("+ Nuevo ticket").click()
    for key, value in dict(
        title="Equipo sin internet",
        location="Laboratorio 4",
        description="PC 01 sin conexión",
    ).items():
        a.locator("[name=" + key + "]").fill(value)
    a.get_by_text("Enviar reporte").click()
    f = a.locator("section small").first.inner_text()
    co = login("coord")
    co.get_by_text(f, exact=True).click()
    co.locator("select").select_option(label="soporte")
    co.get_by_text("Asignar", exact=True).click()
    co.get_by_text("Asignado", exact=True).first.wait_for()
    ag = login("soporte")
    ag.get_by_text(f, exact=True).click()
    ag.get_by_text("Tomar caso").click()
    ag.locator("textarea").fill("Se restableció la conexión")
    ag.get_by_text("Resolver", exact=True).click()
    ag.get_by_text("Solución", exact=True).wait_for()
    for i in range(10):
        a.get_by_text("Avisos", exact=True).first.click()
        a.wait_for_timeout(400)
        if a.get_by_text(f, exact=True).count() and a.get_by_text("Actualizar").count():
            break
    a.get_by_text(f, exact=True).click()
    expect(
        a.get_by_text("Se restableció la conexión", exact=True).first
    ).to_be_visible()
    assert a.evaluate("document.documentElement.scrollWidth<=innerWidth")
    b = login("luis")
    expect(b.get_by_text(f, exact=True)).to_have_count(0)
    if os.getenv("SHOT"):
        a.screenshot(path=os.environ["SHOT"], full_page=True)
    print(
        "OK · Chromium 390 px, registro, reporte, asignación, toma, solución, bandeja y aislamiento",
        f,
    )
    browser.close()
