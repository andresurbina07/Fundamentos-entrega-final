from datetime import datetime

#Sección 3.1
productos = []
ventas = []
alertas = []

#Archivos CSV y sus encabezados
archivo_inventario = "inventario.csv"
archivo_ventas = "ventas.csv"
encabezado_inventario = "codigo,nombre,categoria,stock,stock_minimo,precio_compra,precio_venta,fecha_vencimiento"
encabezado_ventas = "numero_factura,fecha,codigo_producto,cantidad,subtotal,impuestos,total"

#Funciones
#Crear el archivo con sus encabezados si no existe (o si está vacío)
def crear_archivo_si_no_existe(nombre_archivo, encabezado):
    try:
        archivo = open(nombre_archivo, "r", encoding="utf-8")
        primera_linea = archivo.readline()
        archivo.close()
        if primera_linea.strip() == "":
            archivo = open(nombre_archivo, "w", encoding="utf-8")
            archivo.write(encabezado + "\n")
            archivo.close()
    except FileNotFoundError:
        archivo = open(nombre_archivo, "w", encoding="utf-8")
        archivo.write(encabezado + "\n")
        archivo.close()

#Guardar la lista productos en inventario.csv
def guardar_inventario():
    archivo = open(archivo_inventario, "w", encoding="utf-8")
    archivo.write(encabezado_inventario + "\n")
    for producto in productos:
        datos = [producto["codigo"].replace(",", " "), producto["nombre"].replace(",", " "), producto["categoria"].replace(",", " "), str(producto["stock"]), str(producto["stock_minimo"]), str(round(producto["precio_compra"], 2)), str(round(producto["precio_venta"], 2)), producto["fecha_vencimiento"]]
        archivo.write(",".join(datos) + "\n")
    archivo.close()

#Guardar la lista ventas en ventas.csv (una fila por cada producto vendido)
def guardar_ventas():
    archivo = open(archivo_ventas, "w", encoding="utf-8")
    archivo.write(encabezado_ventas + "\n")
    for venta in ventas:
        for item in venta["productos_vendidos"]:
            datos = [str(venta["numero"]), venta["fecha"], item["codigo"], str(item["cantidad"]), str(round(item["subtotal"], 2)), str(round(item["impuestos"], 2)), str(round(item["total"], 2))]
            archivo.write(",".join(datos) + "\n")
    archivo.close()

#Cargar inventario.csv a la lista productos (el IVA no se guarda en el archivo, se carga como 13)
def cargar_inventario():
    productos.clear()
    crear_archivo_si_no_existe(archivo_inventario, encabezado_inventario)
    archivo = open(archivo_inventario, "r", encoding="utf-8")
    lineas = archivo.readlines()
    archivo.close()
    for linea in lineas[1:]:
        if linea.strip() != "":
            datos = linea.strip().split(",")
            if datos[7] == "":
                datos[7] = "N/A"
            producto = {"codigo": datos[0], "nombre": datos[1], "categoria": datos[2], "stock": int(datos[3]), "stock_minimo": int(datos[4]), "precio_compra": float(datos[5]), "precio_venta": float(datos[6]), "iva": 13.0, "fecha_vencimiento": datos[7]}
            productos.append(producto)

#Cargar ventas.csv a la lista ventas (las filas con el mismo número de factura forman una venta)
def cargar_ventas():
    ventas.clear()
    crear_archivo_si_no_existe(archivo_ventas, encabezado_ventas)
    archivo = open(archivo_ventas, "r", encoding="utf-8")
    lineas = archivo.readlines()
    archivo.close()
    for linea in lineas[1:]:
        if linea.strip() != "":
            datos = linea.strip().split(",")
            numero = int(datos[0])
            venta = None
            for v in ventas:
                if v["numero"] == numero:
                    venta = v
            if venta == None:
                venta = {"numero": numero, "fecha": datos[1], "productos_vendidos": [], "subtotal": 0, "monto_iva": 0, "total_compra": 0}
                ventas.append(venta)
            nombre = datos[2]
            producto = buscar_producto(datos[2])
            if producto != None:
                nombre = producto["nombre"]
            item = {"codigo": datos[2], "nombre": nombre, "cantidad": int(datos[3]), "subtotal": float(datos[4]), "impuestos": float(datos[5]), "total": float(datos[6])}
            venta["productos_vendidos"].append(item)
            venta["subtotal"] += item["subtotal"]
            venta["monto_iva"] += item["impuestos"]
            venta["total_compra"] += item["total"]

#Carga automática al iniciar el programa (primero el inventario y después las ventas)
def cargar_datos():
    cargar_inventario()
    cargar_ventas()

def buscar_producto (codigo):
    for producto in productos:
        if producto["codigo"] == codigo:
            return producto.copy()
    return None
#Nuevo producto
def registrar_producto(producto):
    if buscar_producto(producto["codigo"]) != None:
        return False
    productos.append(producto.copy())
    guardar_inventario()
    return True
#consulta de productos
def listar_productos():
    lista = []
    for producto in productos:
        lista.append(producto.copy())
    return lista
#Agregar unidades (si llega el costo, se recalcula con promedio ponderado)
def actualizar_stock(codigo, cantidad, costo=None):
    if type(cantidad) != int or cantidad <= 0:
        return False
    for producto in productos:
        if producto["codigo"]== codigo:
            if costo != None:
                total = producto["stock"] + cantidad
                producto["precio_compra"] = (producto["stock"] * producto["precio_compra"] + cantidad * costo) / total
            producto["stock"] += cantidad
            guardar_inventario()
            return True
    return False
#Descontar unidades
def descontar_stock(codigo, cantidad):
    if type(cantidad) != int or cantidad <= 0:
        return False
    for producto in productos:
        if producto["codigo"] == codigo:
            if producto["stock"] < cantidad:
                return False
            producto["stock"] -= cantidad
            guardar_inventario()
            return True
    return False

#Función de ventas
#Número de la siguiente factura (el mayor que exista + 1)
def siguiente_numero_factura():
    mayor = 0
    for venta in ventas:
        if venta["numero"] > mayor:
            mayor = venta["numero"]
    return mayor + 1

#Guardar venta realizada
def registrar_venta(venta):
    nueva_venta = venta.copy()
    detalles = []
    for item in venta["productos_vendidos"]:
        detalle = item.copy()
        producto = buscar_producto(detalle["codigo"])
        detalle["subtotal"] = detalle["cantidad"] * producto["precio_venta"]
        detalle["impuestos"] = detalle["subtotal"] * producto["iva"] / 100
        detalle["total"] = detalle["subtotal"] + detalle["impuestos"]
        detalles.append(detalle)
    nueva_venta["productos_vendidos"] = detalles
    nueva_venta["numero"] = siguiente_numero_factura()
    nueva_venta["fecha"] = datetime.now().strftime("%d/%m/%Y")
    ventas.append(nueva_venta)
    guardar_ventas()
    return True
#Consultar ventas
def listar_ventas():
    lista = []
    for venta in ventas:
        copia = venta.copy()
        detalles = []
        for item in venta["productos_vendidos"]:
            detalles.append(item.copy())
        copia["productos_vendidos"] = detalles
        lista.append(copia)
    return lista
#Alertas
#Alertas inventario
def guardar_alertas(nuevas_alertas):
    alertas.clear()
    for alerta in nuevas_alertas:
        alertas.append(alerta.copy())
    return True
#Alertas registradas
def listar_alertas():
    lista = []
    for alerta in alertas:
        lista.append(alerta.copy())
    return lista
