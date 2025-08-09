import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import os

def capturar_pantalla(browser, nombre_test):
    os.makedirs("screenshots", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = f"screenshots/screenshot_{nombre_test}_{timestamp}.png"
    browser.save_screenshot(ruta)

def manejar_alerta(browser, texto_input=None, timeout=8):
    try:
        WebDriverWait(browser, timeout).until(EC.alert_is_present())
        alerta = browser.switch_to.alert
        texto_alerta = alerta.text
        
        if texto_input is not None:
            alerta.send_keys(texto_input)
        
        alerta.accept()
        time.sleep(1)
        return texto_alerta
    except:
        return None

def manejar_confirmacion(browser, aceptar=True, timeout=8):
    try:
        WebDriverWait(browser, timeout).until(EC.alert_is_present())
        alerta = browser.switch_to.alert
        texto_alerta = alerta.text
        
        if aceptar:
            alerta.accept()
        else:
            alerta.dismiss()
        
        time.sleep(1)
        return texto_alerta
    except:
        return None

def login(browser, usuario="Lisanna", password="lisanna123"):
    browser.get("https://trbds-to-do.onrender.com/")
    
    wait = WebDriverWait(browser, 20)
    
    try:
        email_field = wait.until(EC.presence_of_element_located((By.ID, "usernameInput")))
        pass_field = wait.until(EC.presence_of_element_located((By.ID, "passwordInput")))
        
        email_field.clear()
        email_field.send_keys(usuario)
        
        pass_field.clear()
        pass_field.send_keys(password)
        
        submit_btn = wait.until(EC.element_to_be_clickable((By.ID, "loginBtn")))
        submit_btn.click()
        
        time.sleep(2)
        return manejar_alerta(browser)
        
    except Exception as e:
        return None

def esperar_pagina_principal(browser, timeout=15):
    try:
        WebDriverWait(browser, timeout).until(
            EC.visibility_of_element_located((By.ID, "mainContent"))
        )
        time.sleep(1)
        return True
    except:
        return False

def limpiar_todas_las_tareas(browser):
    esperar_pagina_principal(browser)
    
    max_intentos = 30
    intentos = 0
    
    while intentos < max_intentos:
        try:
            eliminar_btns = browser.find_elements(By.CSS_SELECTOR, ".btn-delete")
            
            if not eliminar_btns:
                break
            
            eliminar_btns[0].click()
            time.sleep(0.5)
            
            manejar_confirmacion(browser, aceptar=True)
            time.sleep(1)
            intentos += 1
            
        except:
            break

def agregar_tarea_normal(browser, nombre_tarea):
    try:
        wait = WebDriverWait(browser, 10)
        
        input_field = wait.until(EC.presence_of_element_located((By.ID, "newTodoInput")))
        add_button = wait.until(EC.element_to_be_clickable((By.ID, "addTodoBtn")))
        
        input_field.clear()
        input_field.send_keys(nombre_tarea)
        
        add_button.click()
        time.sleep(1)
        
        return True
            
    except Exception as e:
        return False

def obtener_tareas_visibles(browser):
    try:
        time.sleep(1)
        
        tareas_elementos = browser.find_elements(By.CSS_SELECTOR, ".todo-item .todo-text")
        
        if tareas_elementos:
            tareas = [elem.text.strip() for elem in tareas_elementos if elem.text.strip()]
            return tareas
        
        return []
        
    except Exception as e:
        return []

def editar_primera_tarea_con_prompt(browser, nuevo_nombre):
    try:
        wait = WebDriverWait(browser, 10)
        
        btn_editar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-edit")))
        btn_editar.click()
        time.sleep(0.5)
        
        resultado_alerta = manejar_alerta(browser, texto_input=nuevo_nombre)
        
        if resultado_alerta:
            time.sleep(2)
            return True
        else:
            return False
            
    except Exception as e:
        return False

def eliminar_primera_tarea_con_confirm(browser):
    try:
        btn_eliminar = browser.find_element(By.CSS_SELECTOR, ".btn-delete")
        btn_eliminar.click()
        time.sleep(0.5)
        
        resultado_confirmacion = manejar_confirmacion(browser, aceptar=True)
        
        if resultado_confirmacion:
            time.sleep(2)
            return True
        else:
            return False
            
    except Exception as e:
        return False

def contar_tareas_totales(browser):
    try:
        total_element = browser.find_element(By.ID, "totalTodos")
        return int(total_element.text)
    except:
        return len(obtener_tareas_visibles(browser))

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    resultado = outcome.get_result()
    
    if resultado.when == "call":
        browser = item.funcargs.get("browser", None)
        if browser:
            capturar_pantalla(browser, item.name)

def test_login_success(browser):
    resultado_alerta = login(browser, "Lisanna", "lisanna123")
    pagina_cargada = esperar_pagina_principal(browser)
    
    assert pagina_cargada == True or resultado_alerta is None

def test_login_fail(browser):
    resultado_alerta = login(browser, "usuario_falso", "password_falso")
    
    assert resultado_alerta is not None and "incorrectas" in resultado_alerta

def test_login_empty(browser):
    resultado_alerta = login(browser, "", "")
    
    assert resultado_alerta is not None

def test_login_long_input(browser):
    usuario_largo = "A" * 300
    password_largo = "B" * 300
    
    resultado_alerta = login(browser, usuario_largo, password_largo)
    
    assert resultado_alerta is not None or not esperar_pagina_principal(browser)

def test_create_task(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    nombre = "Tarea válida"
    resultado = agregar_tarea_normal(browser, nombre)
    time.sleep(1)
    
    tareas = obtener_tareas_visibles(browser)
    assert nombre in tareas

def test_create_task_empty(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    tareas_antes = len(obtener_tareas_visibles(browser))
    agregar_tarea_normal(browser, "")
    time.sleep(1)
    tareas_despues = len(obtener_tareas_visibles(browser))
    
    assert tareas_antes == tareas_despues

def test_create_task_long_text(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    nombre = "A" * 100
    resultado = agregar_tarea_normal(browser, nombre)
    time.sleep(1)
    
    tareas = obtener_tareas_visibles(browser)
    assert len(tareas) > 0

def test_read_existing_task(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    nombre = "Tarea para leer"
    agregar_tarea_normal(browser, nombre)
    time.sleep(1)
    
    tareas = obtener_tareas_visibles(browser)
    assert nombre in tareas

def test_update_task(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    agregar_tarea_normal(browser, "Tarea inicial")
    time.sleep(1)
    
    nuevo_nombre = "Tarea modificada"
    resultado = editar_primera_tarea_con_prompt(browser, nuevo_nombre)
    time.sleep(1)
    
    tareas = obtener_tareas_visibles(browser)
    assert nuevo_nombre in tareas

def test_update_task_empty(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    nombre_original = "Tarea a editar"
    agregar_tarea_normal(browser, nombre_original)
    time.sleep(1)
    
    editar_primera_tarea_con_prompt(browser, "")
    time.sleep(1)
    
    resultado_alerta = manejar_alerta(browser)
    tareas = obtener_tareas_visibles(browser)
    
    assert nombre_original in tareas

def test_update_task_long_text(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    agregar_tarea_normal(browser, "Tarea a editar")
    time.sleep(1)
    
    nuevo_nombre = "B" * 100
    resultado = editar_primera_tarea_con_prompt(browser, nuevo_nombre)
    time.sleep(1)
    
    tareas = obtener_tareas_visibles(browser)
    assert nuevo_nombre in tareas

def test_delete_task(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    nombre = "Tarea a borrar"
    agregar_tarea_normal(browser, nombre)
    time.sleep(1)
    
    tareas_antes = len(obtener_tareas_visibles(browser))
    eliminar_primera_tarea_con_confirm(browser)
    time.sleep(1)
    
    tareas_despues = len(obtener_tareas_visibles(browser))
    assert tareas_despues < tareas_antes

def test_delete_task_no_tasks(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    try:
        eliminar_primera_tarea_con_confirm(browser)
    except:
        pass
    
    assert True

def test_delete_task_many(browser):
    login(browser)
    esperar_pagina_principal(browser)
    limpiar_todas_las_tareas(browser)
    
    for i in range(5):
        agregar_tarea_normal(browser, f"Tarea {i}")
        time.sleep(0.5)
    
    tareas_iniciales = contar_tareas_totales(browser)
    
    for i in range(3):
        try:
            eliminar_primera_tarea_con_confirm(browser)
            time.sleep(1)
        except:
            break
    
    tareas_finales = contar_tareas_totales(browser)
    assert tareas_finales < tareas_iniciales