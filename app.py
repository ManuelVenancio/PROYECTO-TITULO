import os
import sqlite3
from datetime import datetime
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = 'super_secret_key_carbon_selva'
DB_NAME = 'inventario_v5.db'

# ==========================================
# 1. GENERADOR DE HTML DIRECTOS 'DEFRENTE' Y CSS
# ==========================================
def crear_archivos():
    # ---- STYLE CSS DIRÉCTAMENTE EN CARPETA RAÍZ ----
    with open('style.css', 'w', encoding='utf-8') as f:
        f.write('''
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        body { font-family: 'Inter', sans-serif; background-color: #f1f5f9; color: #334155; }
        .sidebar { background-color: #ffffff; min-height: 100vh; color: #0f172a; padding-top: 20px; border-right: 1px solid #e2e8f0; }
        .sidebar-brand { font-weight: 800; font-size: 1.5rem; color: #0f172a; text-align: center; margin-bottom: 30px; letter-spacing: 1px; }
        .nav-link { color: #64748b; margin: 5px 15px; border-radius: 8px; transition: all 0.3s ease; padding: 12px 20px; font-weight: 600; }
        .nav-link:hover, .nav-link.active { background-color: #3b82f6; color: white; }
        .nav-link i { margin-right: 10px; width: 20px; text-align: center; }
        .card { border: none; border-radius: 15px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05); transition: transform 0.2s; background: #fff; }
        .card:hover { transform: translateY(-3px); }
        .card-title { color: #64748b; font-size: 0.9rem; font-weight: 700; text-transform: uppercase; }
        .card-value { font-size: 2rem; font-weight: 700; color: #0f172a; }
        .table-wrapper { background: white; border-radius: 15px; padding: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
        .table thead th { border-bottom: 2px solid #e2e8f0; color: #64748b; font-weight: 600; text-transform: uppercase; font-size: 0.85rem; }
        .table tbody td { vertical-align: middle; color: #1e293b; font-weight: 500; }
        .btn-primary { background-color: #3b82f6; border: none; padding: 10px 25px; border-radius: 8px; font-weight: 600; }
        .btn-primary:hover { background-color: #2563eb; }
        .form-control, .form-select { border-radius: 8px; padding: 12px 15px; border: 1px solid #cbd5e1; }
        .form-control:focus { border-color: #3b82f6; box-shadow: 0 0 0 0.25rem rgba(59, 130, 246, 0.25); }
        .val-danger { color: #ef4444; font-weight: bold; }
        .val-primary { color: #3b82f6; font-weight: bold; }
        .val-success { color: #10b981; font-weight: bold; }

        .nav-pills { background: #f1f5f9; padding: 8px; border-radius: 15px; display: inline-flex; gap: 5px; margin-bottom: 25px; }
        .nav-pills .nav-link { color: #64748b; font-weight: 600; border-radius: 10px; padding: 10px 25px; transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1); cursor: pointer; }
        .nav-pills .nav-link:hover { color: #3b82f6; background: #e2e8f0; }
        .nav-pills .nav-link.active { background: #3b82f6; color: white; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4); transform: translateY(-2px); }
        .tab-content { overflow: hidden; padding-top: 10px; }
        .tab-pane { display: none; }
        .tab-pane.active { display: block; animation: slideInPanel 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
        
        @keyframes slideInPanel { 0% { opacity: 0; transform: translateX(50px); } 100% { opacity: 1; transform: translateX(0); } }
        ''')

    # ---- HTML LOGÍN BASE COMPLETA ----
    with open('login.html', 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>User Login - Carbon Selva</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <link href="/style.css" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { background: linear-gradient(135deg, #020617 0%, #1e3a8a 50%, #4c1d95 100%); height: 100vh; display: flex; align-items: center; justify-content: center; overflow: hidden; }
        #loader-wrapper { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: #09090b; z-index: 9999; display: flex; flex-direction: column; align-items: center; justify-content: center; transition: opacity 0.8s ease, visibility 0.8s ease; }
        .scene { width: 150px; height: 150px; perspective: 600px; }
        .cube { width: 100%; height: 100%; position: relative; transform-style: preserve-3d; animation: spinCube 3s infinite linear; }
        .face { position: absolute; width: 150px; height: 150px; background: rgba(255, 255, 255, 0.03); border: 2px solid #00f6ff; box-shadow: 0 0 20px rgba(0, 246, 255, 0.6), inset 0 0 30px rgba(59, 130, 246, 0.7); }
        .front { transform: rotateY(0deg) translateZ(75px); } .right { transform: rotateY(90deg) translateZ(75px); }
        .back { transform: rotateY(180deg) translateZ(75px); } .left { transform: rotateY(-90deg) translateZ(75px); }
        .top { transform: rotateX(90deg) translateZ(75px); } .bottom { transform: rotateX(-90deg) translateZ(75px); }
        @keyframes spinCube { 0% { transform: rotateX(0deg) rotateY(0deg); } 100% { transform: rotateX(360deg) rotateY(360deg); } }
        .loader-text { margin-top: 50px; color: #fff; font-size: 1.2rem; letter-spacing: 5px; text-transform: uppercase; animation: pulseText 1.5s infinite alternate; }
        @keyframes pulseText { 0% { text-shadow: 0 0 10px #00f6ff; } 100% { text-shadow: 0 0 30px #3b82f6, 0 0 10px #fff; } }
        .login-container { width: 850px; height: 500px; background: #ffffff; border-radius: 20px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); display: flex; overflow: hidden; position: relative; opacity: 0; transform: scale(0.9); transition: all 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
        .login-container.show { opacity: 1; transform: scale(1); }
        .left-panel { flex: 1.2; position: relative; background: #fff; overflow: hidden; }
        .blob-1 { position: absolute; top: -150px; left: -100px; width: 450px; height: 600px; background: linear-gradient(135deg, #1e40af, #6366f1); border-radius: 40% 60% 70% 30% / 40% 50% 60% 50%; transform: rotate(-20deg); }
        .blob-2 { position: absolute; bottom: -80px; left: -50px; width: 250px; height: 250px; background: linear-gradient(135deg, #0284c7, #38bdf8); border-radius: 50% 40% 60% 40% / 60% 50% 40% 50%; }
        .blob-3 { position: absolute; bottom: -100px; right: -20px; width: 250px; height: 250px; background: linear-gradient(135deg, #4338ca, #8b5cf6); border-radius: 40% 50% 30% 60% / 50% 30% 60% 40%; }
        .white-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: radial-gradient(circle at 100% 50%, rgba(255,255,255,1) 15%, rgba(255,255,255,0) 60%); }
        .right-panel { flex: 1; padding: 50px 60px; display: flex; flex-direction: column; justify-content: center; background: #fff; z-index: 2; }
        h2 { color: #1e293b; font-weight: 700; font-size: 28px; margin-bottom: 40px; text-align: center; }
        .input-group { position: relative; margin-bottom: 25px; } .input-group i { position: absolute; left: 20px; top: 50%; transform: translateY(-50%); color: #64748b; font-size: 18px; }
        .input-group input { width: 100%; padding: 15px 20px 15px 55px; background: #f1f5f9; border: none; border-radius: 30px; font-size: 14px; color: #334155; outline: none; transition: 0.3s; }
        .input-group input:focus { background: #e2e8f0; box-shadow: inset 0 0 5px rgba(0,0,0,0.05); }
        .btn-login { width: 100%; padding: 15px; margin-top: 10px; background: linear-gradient(to right, #0ea5e9, #3b82f6, #6366f1); border: none; border-radius: 30px; color: white; font-weight: 600; font-size: 16px; letter-spacing: 1px; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; }
        .btn-login:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(59, 130, 246, 0.4); }
        .error-msg { text-align: center; color: #ef4444; font-size: 13px; margin-bottom: 15px; font-weight: bold; }
    </style>
</head>
<body>
    <div id="loader-wrapper">
        <div class="scene">
            <div class="cube"><div class="face front"></div><div class="face back"></div><div class="face right"></div><div class="face left"></div><div class="face top"></div><div class="face bottom"></div></div>
        </div>
        <div class="loader-text">Iniciando Sistema</div>
    </div>
    <div class="login-container" id="loginCard">
        <div class="left-panel"><div class="blob-1"></div><div class="blob-2"></div><div class="blob-3"></div><div class="white-overlay"></div></div>
        <div class="right-panel">
            <h2>User Login</h2>
            #ERROR#
            <form method="POST">
                <div class="input-group"><i class="fas fa-user"></i><input type="text" name="username" placeholder="Username" required autocomplete="off"></div>
                <div class="input-group"><i class="fas fa-lock"></i><input type="password" name="password" placeholder="Password" required></div>
                <button type="submit" class="btn-login">LOGIN</button>
            </form>
        </div>
    </div>
    <script>
        window.addEventListener('load', function() { setTimeout(function() { document.getElementById('loader-wrapper').style.opacity = '0'; document.getElementById('loader-wrapper').style.visibility = 'hidden'; document.getElementById('loginCard').classList.add('show'); }, 2500); });
    </script>
</body>
</html>''')

    # ---- HTML BASE ----
    with open('base.html', 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Carbon Selva J&B</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <!-- Llamando mi hoja local por puerto directo -->
    <link rel="stylesheet" href="/style.css"> 
</head>
<body>
    <div class="d-flex">
        <div class="sidebar" style="width: 280px;">
            <div class="sidebar-brand">CARBON SELVA</div>
            <ul class="nav flex-column">
                <li class="nav-item"><a class="nav-link #L_INDEX#" href="/index"><i class="fas fa-chart-pie"></i> Resumen</a></li>
                <li class="nav-item"><a class="nav-link #L_NUEVO#" href="/nuevo"><i class="fas fa-plus-circle"></i> Nuevo Registro</a></li>
                <li class="nav-item"><a class="nav-link #L_INVEN#" href="/inventario"><i class="fas fa-box-open"></i> Inventario</a></li>
                <li class="nav-item"><a class="nav-link #L_HISTO#" href="/historial"><i class="fas fa-history"></i> Historial</a></li>
                <li class="nav-item"><a class="nav-link #L_CLIEN#" href="/clientes"><i class="fas fa-users"></i> Clientes</a></li>
                <li class="nav-item"><a class="nav-link #L_FLOTA#" href="/flota"><i class="fas fa-truck"></i> Flota</a></li>
                <li class="nav-item"><a class="nav-link #L_TRABA#" href="/trabajadores"><i class="fas fa-hard-hat"></i> Trabajadores</a></li>
                <li class="nav-item mt-5"><a class="nav-link text-danger" href="/logout"><i class="fas fa-sign-out-alt"></i> Cerrar Sesión</a></li>
            </ul>
        </div>
        <div class="flex-grow-1 p-5">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2 class="fw-bold">#TITULO#</h2>
                <div class="text-muted"><i class="fas fa-user-circle"></i> Hola, <strong>#USERNAME#</strong></div>
            </div>
            
            #CONTENT#
            
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>''')

    # ---- INDEX HTML ----
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write('''<div class="row g-4">
    <div class="col-md-6"><div class="card p-4"><div class="card-title">Capital en Inventario</div><div class="card-value text-success">S/ #VAL_INV#</div></div></div>
    <div class="col-md-6"><div class="card p-4"><div class="card-title">Mercadería Total (Kg/Und)</div><div class="card-value text-primary">#CANT_ITEMS#</div></div></div>
    <div class="col-md-6"><div class="card p-4"><div class="card-title">Cuentas por Cobrar</div><div class="card-value text-danger">S/ #DEUDA#</div></div></div>
    <div class="col-md-6"><div class="card p-4"><div class="card-title">Clientes Registrados</div><div class="card-value text-dark">#CLIENTES#</div></div></div>
</div>''')

    # ---- INVENTARIO HTML ----
    with open('inventario.html', 'w', encoding='utf-8') as f:
        f.write('''<div class="table-wrapper">
    <table class="table table-hover text-center align-middle">
        <thead><tr><th>ID</th><th>Categoría</th><th>Producto</th><th>Stock Actual</th><th>Precio Unit.</th><th>Costo Total</th><th>Acción</th></tr></thead>
        <tbody>
            #FILAS#
        </tbody>
    </table>
</div>

<div class="modal fade" id="modalSacar" tabindex="-1">
    <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content p-3">
            <div class="modal-header"><h5 class="modal-title fw-bold fs-4" id="modal_nombre">Producto</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
            <form action="/sacar_mercaderia" method="POST">
                <div class="modal-body text-center">
                    <p class="text-muted mb-4" id="modal_info"></p><input type="hidden" name="id_prod" id="modal_prod_id">
                    <label class="fw-bold mb-2">¿Cuántos Kilos/Unidades retirará?</label>
                    <input type="number" name="cantidad" id="modal_input_retirar" class="form-control form-control-lg text-center mx-auto mb-4" style="width: 200px;" required>
                    <div class="p-3 bg-light rounded text-start">
                        <div class="fs-5 mb-2 val-danger" id="lbl_val_ret">Valor a retirar: S/ 0.00</div>
                        <div class="fs-5 mb-2 val-primary" id="lbl_stk_res">Stock restante: --</div>
                        <div class="fs-5 val-success" id="lbl_val_res">Valor restante: S/ 0.00</div>
                    </div>
                </div>
                <div class="modal-footer"><button type="submit" class="btn btn-danger w-100 py-2 fs-5">Confirmar Retiro</button></div>
            </form>
        </div>
    </div>
</div>
<!-- JS INCORPORADO PARA LA ACCIÓN FLUIDA LECTURA DEDOM POST TENDER-->
<script>
    let currentStock = 0; let currentPrecio = 0;
    function abrirModal(id, nombre, stock, precio) {
        document.getElementById('modal_prod_id').value = id;
        document.getElementById('modal_nombre').innerText = `Sacar: ${nombre}`;
        document.getElementById('modal_info').innerText = `Stock Actual: ${stock} | Precio: S/ ${precio.toFixed(2)}`;
        document.getElementById('modal_input_retirar').value = '';
        currentStock = stock; currentPrecio = precio;
        calcularValores();
        new bootstrap.Modal(document.getElementById('modalSacar')).show();
    }
    // Funciona tras la evaluación del script incrustado
    document.getElementById('modal_input_retirar').addEventListener('input', calcularValores);
    function calcularValores() {
        let ret = parseInt(document.getElementById('modal_input_retirar').value) || 0;
        if(ret > currentStock) {
            document.getElementById('lbl_val_ret').innerText = "¡Error: Supera el stock actual!"; return;
        }
        let valRetirar = ret * currentPrecio;
        let stockRes = currentStock - ret;
        let valRes = stockRes * currentPrecio;
        document.getElementById('lbl_val_ret').innerText = `Valor a retirar: S/ ${valRetirar.toFixed(2)}`;
        document.getElementById('lbl_stk_res').innerText = `Stock restante: ${stockRes}`;
        document.getElementById('lbl_val_res').innerText = `Valor restante: S/ ${valRes.toFixed(2)}`;
    }
</script>''')

    # ---- TABLA COMUN GENERIC HTML ----
    with open('tabla.html', 'w', encoding='utf-8') as f:
        f.write('''<div class="table-wrapper">
    <table class="table table-hover text-center align-middle">
        <thead><tr>#COLUMNAS#</tr></thead>
        <tbody>
            #FILAS#
        </tbody>
    </table>
</div>''')

    # ---- NUEVO TABLA ----
    with open('nuevo.html', 'w', encoding='utf-8') as f:
        f.write('''<div class="card p-4">
    #MSJ_ALERTA#
    
    <ul class="nav nav-pills" id="misTabs">
        <li class="nav-item"><a class="nav-link active" data-bs-toggle="pill" href="#cat">Categoría</a></li>
        <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#prod">Producto</a></li>
        <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#cli">Cliente</a></li>
        <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#flota">Flota</a></li>
        <li class="nav-item"><a class="nav-link" data-bs-toggle="pill" href="#trab">Trabajador</a></li>
    </ul>

    <div class="tab-content mt-4">
        <!-- Categoria -->
        <div class="tab-pane active" id="cat">
            <form action="/guardar_cat" method="POST" class="w-50">
                <label class="form-label fw-bold">Nombre Categoría</label><input type="text" name="nombre" class="form-control mb-3" required>
                <button class="btn btn-primary">Guardar Categoría</button>
            </form>
        </div>
        <!-- Producto -->
        <div class="tab-pane" id="prod">
            <form action="/guardar_prod" method="POST" class="w-50">
                <label class="form-label fw-bold">Categoría</label>
                <select name="categoria" class="form-select mb-3">
                    #OPTIONS_CAT#
                </select>
                <label class="form-label fw-bold">Nombre del Producto</label><input type="text" name="nombre" class="form-control mb-3" required>
                <label class="form-label fw-bold">Cantidad / Kilos Iniciales</label><input type="number" name="cantidad" class="form-control mb-3" required>
                <label class="form-label fw-bold">Precio Unitario (S/)</label><input type="number" step="0.01" name="precio" class="form-control mb-3" required>
                <button class="btn btn-primary">Guardar Producto</button>
            </form>
        </div>
        <!-- Cliente -->
        <div class="tab-pane" id="cli">
            <form action="/guardar_cli" method="POST" class="w-50">
                <label class="form-label fw-bold">Empresa</label><input type="text" name="emp" class="form-control mb-3" required>
                <label class="form-label fw-bold">Representante</label><input type="text" name="rep" class="form-control mb-3" required>
                <label class="form-label fw-bold">Ciudad</label><input type="text" name="ciu" class="form-control mb-3" required>
                <button class="btn btn-primary">Guardar Cliente</button>
            </form>
        </div>
        <!-- Flota -->
        <div class="tab-pane" id="flota">
            <form action="/guardar_flota" method="POST" class="w-50">
                <label class="form-label fw-bold">Tipo Vehículo</label>
                <select name="tipo" class="form-select mb-3">
                    <option value="Mototaxi">Mototaxi</option><option value="Taxi">Taxi</option>
                    <option value="Motocarga">Motocarga</option><option value="Camión">Camión</option>
                </select>
                <label class="form-label fw-bold">Placa</label><input type="text" name="placa" class="form-control mb-3" required>
                <label class="form-label fw-bold">Capacidad (Kg)</label><input type="number" step="0.1" name="capacidad" class="form-control mb-3" required>
                <button class="btn btn-primary">Guardar Vehículo</button>
            </form>
        </div>
        <!-- Trabajador -->
        <div class="tab-pane" id="trab">
            <form action="/guardar_trabajador" method="POST" class="w-50">
                <label class="form-label fw-bold">Nombre Completo</label><input type="text" name="nombre" class="form-control mb-3" required>
                <label class="form-label fw-bold">Estatus</label>
                <select name="estatus" class="form-select mb-3">
                    <option value="Activo">Activo</option><option value="Retirado">Retirado</option>
                </select>
                <label class="form-label fw-bold">Fecha Ingreso</label><input type="date" name="fecha" class="form-control mb-3" required>
                <button class="btn btn-primary">Guardar Trabajador</button>
            </form>
        </div>
    </div>
</div>''')

# ==========================================
# CUSTOM MOTOR "RENDERIZADO TEXTUAL HTML LOCAL" MÍO - EN EL RAÍZ
# ==========================================
def responder_vista(nombre_html, context={}, aplicar_base=True):
    with open(nombre_html, 'r', encoding='utf-8') as f:
        archivo_crudo = f.read()

    # Reemplazar cuerpo interior en child htmls directos  
    for key, var in context.items():
        archivo_crudo = archivo_crudo.replace(f"#{key}#", str(var))

    if aplicar_base:
        # Añade la cáscara del menú Dashboard lateral global "defrente" al wrapper de archivo original
        with open('base.html', 'r', encoding='utf-8') as f:
            texto_base = f.read()

        texto_base = texto_base.replace('#CONTENT#', archivo_crudo)
        texto_base = texto_base.replace('#USERNAME#', session.get('username', 'Usuario'))

        # Pasamos variables del header superior y links de Base wrapper: TITULO, Links "active"
        for key, var in context.items():
            texto_base = texto_base.replace(f"#{key}#", str(var))
            
        # Filtros vacíos residuales no ejecutados y ocultados a "" (p.ej menu botones active residuales)
        for limpie_menu in ['L_INDEX', 'L_NUEVO', 'L_INVEN', 'L_HISTO', 'L_CLIEN', 'L_FLOTA', 'L_TRABA', 'TITULO']:
            texto_base = texto_base.replace(f"#{limpie_menu}#", '')
            
        salida_respuesta_completa = texto_base
    else:
        # Páginas únicas autónomas ejemplo LoginPage. Lanza solo variables a borrar si fallara context..
        salida_respuesta_completa = archivo_crudo.replace('#ERROR#', '')

    # Transmite la Salida cruda textual emulada en Response Browser
    return app.response_class(salida_respuesta_completa, mimetype='text/html')

# ==========================================
# 2. BASE DE DATOS LOCAL MOTOR TÍPICO SQLite
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS categorias (id INTEGER PRIMARY KEY, user_id INTEGER, nombre TEXT UNIQUE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, user_id INTEGER, empresa TEXT, representante TEXT, ciudad TEXT, deuda REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, user_id INTEGER, categoria TEXT, nombre TEXT, cantidad INTEGER, precio_unitario REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS historial (id INTEGER PRIMARY KEY, user_id INTEGER, tipo TEXT, producto TEXT, cantidad INTEGER, valor REAL, fecha TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS movilidad (id INTEGER PRIMARY KEY, user_id INTEGER, tipo TEXT, placa TEXT, capacidad_kg REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS trabajadores (id INTEGER PRIMARY KEY, user_id INTEGER, nombre TEXT, estatus TEXT, fecha_ingreso TEXT)''')
    
    c.execute("SELECT * FROM usuarios WHERE username='MVENANCIO'")
    if not c.fetchone():
        c.execute("INSERT INTO usuarios (username, password) VALUES ('MVENANCIO', '1234')")
        uid = c.lastrowid
        c.execute("INSERT INTO categorias (user_id, nombre) VALUES (?,?)", (uid, 'Granos'))
        c.execute("INSERT INTO productos (user_id, categoria, nombre, cantidad, precio_unitario) VALUES (?,?,?,?,?)", (uid, 'Granos', 'Café', 100, 20.0))
    conn.commit()
    conn.close()

def get_db(): return sqlite3.connect(DB_NAME)

# ==========================================
# RUTEO DE RECURSOS EXTERNOS MANUAL (.CSS "DEFRENTE" HTTP SERVIDOR PUERTO)
# ==========================================
@app.route('/style.css')
def ruteo_css():
    with open('style.css', 'r', encoding='utf-8') as archivo_estilos:
        # Se envía localmente por MIME CSS para lectura en el explorador defrente (Linker nativo de href)
        return app.response_class(archivo_estilos.read(), mimetype="text/css")


# ==========================================
# 3. RUTAS FUNCIONALIDAD FLASK PURA STRING BUILD Y GET DIRECT
# ==========================================

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        res = conn.execute("SELECT id, username FROM usuarios WHERE username=? AND password=?", (request.form['username'], request.form['password'])).fetchone()
        if res:
            session['user_id'], session['username'] = res[0], res[1]
            return redirect('/index')
        return responder_vista('login.html', {'ERROR': '<div class="error-msg">Credenciales incorrectas</div>'}, aplicar_base=False)
    
    return responder_vista('login.html', {'ERROR': ''}, aplicar_base=False)

@app.route('/logout')
def logout(): session.clear(); return redirect('/')

@app.route('/index')
def index():
    if 'user_id' not in session: return redirect('/')
    uid = session['user_id']
    conn = get_db()
    
    v_i = conn.execute("SELECT SUM(cantidad * precio_unitario) FROM productos WHERE user_id=?", (uid,)).fetchone()[0] or 0
    c_t = conn.execute("SELECT SUM(cantidad) FROM productos WHERE user_id=?", (uid,)).fetchone()[0] or 0
    c_p_c = conn.execute("SELECT SUM(deuda) FROM clientes WHERE user_id=?", (uid,)).fetchone()[0] or 0
    r_cli = conn.execute("SELECT COUNT(*) FROM clientes WHERE user_id=?", (uid,)).fetchone()[0] or 0
    
    ctx = {
        'L_INDEX': 'active', 
        'TITULO': 'Resumen General',
        'VAL_INV': f"{v_i:,.2f}", 
        'CANT_ITEMS': c_t, 
        'DEUDA': f"{c_p_c:,.2f}", 
        'CLIENTES': r_cli
    }
    return responder_vista('index.html', ctx)

@app.route('/nuevo')
def nuevo():
    if 'user_id' not in session: return redirect('/')
    cats = get_db().execute("SELECT nombre FROM categorias WHERE user_id=?", (session['user_id'],)).fetchall()
    
    texto_ops = ""
    for idx_row in cats: texto_ops += f'<option value="{idx_row[0]}">{idx_row[0]}</option>'
    
    mnsje = request.args.get('msj', '')
    formateo_mensj = f'<div class="alert alert-success">{mnsje}</div>' if mnsje != '' else ''
    
    return responder_vista('nuevo.html', {
        'TITULO': 'Añadir Nuevos Registros', 'L_NUEVO': 'active',
        'MSJ_ALERTA': formateo_mensj, 'OPTIONS_CAT': texto_ops
    })

# ======== BACKEND REGISTROS FORMS HTTP POST ===========
@app.route('/guardar_cat', methods=['POST'])
def guardar_cat():
    try: get_db().execute("INSERT INTO categorias (user_id, nombre) VALUES (?,?)", (session['user_id'], request.form['nombre'])).connection.commit()
    except: pass
    return redirect('/nuevo?msj=Categoría%20Guardada')

@app.route('/guardar_prod', methods=['POST'])
def guardar_prod():
    f = request.form
    conn = get_db()
    conn.execute("INSERT INTO productos (user_id, categoria, nombre, cantidad, precio_unitario) VALUES (?,?,?,?,?)", 
                 (session['user_id'], f['categoria'], f['nombre'], int(f['cantidad']), float(f['precio'])))
    conn.execute("INSERT INTO historial (user_id, tipo, producto, cantidad, valor, fecha) VALUES (?,?,?,?,?,?)",
                 (session['user_id'], 'ENTRADA', f['nombre'], f['cantidad'], float(f['precio'])*int(f['cantidad']), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    return redirect('/nuevo?msj=Producto%20Guardado')

@app.route('/guardar_cli', methods=['POST'])
def guardar_cli():
    f = request.form
    get_db().execute("INSERT INTO clientes (user_id, empresa, representante, ciudad, deuda) VALUES (?,?,?,?,0)", 
                 (session['user_id'], f['emp'], f['rep'], f['ciu'])).connection.commit()
    return redirect('/nuevo?msj=Cliente%20Guardado')

@app.route('/guardar_flota', methods=['POST'])
def guardar_flota():
    f = request.form
    get_db().execute("INSERT INTO movilidad (user_id, tipo, placa, capacidad_kg) VALUES (?,?,?,?)", 
                 (session['user_id'], f['tipo'], f['placa'], f['capacidad'])).connection.commit()
    return redirect('/nuevo?msj=Vehículo%20guardado%20en%20Flota')

@app.route('/guardar_trabajador', methods=['POST'])
def guardar_trabajador():
    f = request.form
    get_db().execute("INSERT INTO trabajadores (user_id, nombre, estatus, fecha_ingreso) VALUES (?,?,?,?)", 
                 (session['user_id'], f['nombre'], f['estatus'], f['fecha'])).connection.commit()
    return redirect('/nuevo?msj=Trabajador%20Guardado')


# ====== MODAL ACCIONES =========

@app.route('/inventario')
def inventario():
    if 'user_id' not in session: return redirect('/')
    lista_pd = get_db().execute("SELECT id, categoria, nombre, cantidad, precio_unitario FROM productos WHERE user_id=?", (session['user_id'],)).fetchall()
    
    estructura_tbody = ""
    for d_p in lista_pd:
        tt = f"{(d_p[3]*d_p[4]):.2f}"
        pn = f"{d_p[4]:.2f}"
        
        estructura_tbody += f"<tr>"
        estructura_tbody += f"<td>{d_p[0]}</td><td>{d_p[1]}</td><td class='fw-bold'>{d_p[2]}</td><td>{d_p[3]}</td>"
        estructura_tbody += f"<td>S/ {pn}</td><td class='text-success fw-bold'>S/ {tt}</td>"
        estructura_tbody += f'<td><button class="btn btn-danger btn-sm" onclick="abrirModal({d_p[0]}, \'{d_p[2]}\', {d_p[3]}, {d_p[4]})"><i class="fas fa-minus"></i> Sacar</button></td>'
        estructura_tbody += f"</tr>"

    return responder_vista('inventario.html', {
        'L_INVEN': 'active', 'TITULO': 'Gestión de Inventario', 'FILAS': estructura_tbody
    })

@app.route('/sacar_mercaderia', methods=['POST'])
def sacar_mercaderia():
    id_prod = request.form['id_prod']
    retirar = int(request.form['cantidad'])
    conn = get_db()
    prod = conn.execute("SELECT nombre, cantidad, precio_unitario FROM productos WHERE id=?", (id_prod,)).fetchone()
    if prod and retirar <= prod[1]:
        nuevo_stk = prod[1] - retirar
        conn.execute("UPDATE productos SET cantidad=? WHERE id=?", (nuevo_stk, id_prod))
        conn.execute("INSERT INTO historial (user_id, tipo, producto, cantidad, valor, fecha) VALUES (?,?,?,?,?,?)",
                     (session['user_id'], 'SALIDA', prod[0], retirar, retirar * prod[2], datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    return redirect('/inventario')

# ======== VISTAS DE TABLA DIRECTA MULTI USO PYTHON LOOP ==

def generador_html_grid(title_pag, class_active, head_names_str, table_result_db_array):
    head_renderizado = ""
    for c_i in head_names_str: head_renderizado += f"<th>{c_i}</th>"

    cuerpo_tabla_final = ""
    for row in table_result_db_array:
        formacion = "<tr>"
        for campo in row:
            formacion += f"<td>{campo}</td>"
        formacion += "</tr>"
        cuerpo_tabla_final += formacion
        
    return responder_vista('tabla.html', {
        'TITULO': title_pag,
        class_active: 'active',
        'COLUMNAS': head_renderizado, 
        'FILAS': cuerpo_tabla_final
    })


@app.route('/historial')
def historial():
    if 'user_id' not in session: return redirect('/')
    lista = get_db().execute("SELECT fecha, tipo, producto, cantidad, 'S/ ' || ROUND(valor,2) FROM historial WHERE user_id=? ORDER BY id DESC", (session['user_id'],)).fetchall()
    return generador_html_grid('Historial Movimientos', 'L_HISTO', ['Fecha', 'Tipo', 'Producto', 'Cantidad', 'Impacto'], lista)

@app.route('/clientes')
def clientes():
    if 'user_id' not in session: return redirect('/')
    lista = get_db().execute("SELECT empresa, representante, ciudad, 'S/ ' || ROUND(deuda,2) FROM clientes WHERE user_id=?", (session['user_id'],)).fetchall()
    return generador_html_grid('Directorio Clientes', 'L_CLIEN', ['Empresa', 'Representante', 'Ciudad', 'Deuda'], lista)

@app.route('/flota')
def flota():
    if 'user_id' not in session: return redirect('/')
    lista = get_db().execute("SELECT tipo, placa, capacidad_kg FROM movilidad WHERE user_id=?", (session['user_id'],)).fetchall()
    return generador_html_grid('Directorio de Flota Movilidad', 'L_FLOTA', ['Tipo de Vehículo', 'Placa', 'Capacidad (Kilos)'], lista)

@app.route('/trabajadores')
def trabajadores():
    if 'user_id' not in session: return redirect('/')
    lista = get_db().execute("SELECT nombre, estatus, fecha_ingreso FROM trabajadores WHERE user_id=?", (session['user_id'],)).fetchall()
    return generador_html_grid('Directorio de Personal', 'L_TRABA', ['Nombre Completo', 'Estatus', 'Fecha Ingreso'], lista)


if __name__ == '__main__':
    crear_archivos() 
    init_db()
    app.run(debug=True)