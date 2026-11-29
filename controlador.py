import modelo
import reportes_ctrl
import vista
from datetime import datetime


# Revisar la fecha
def fecha_valida(fecha: str) -> bool:
    try:
        datetime.strptime(fecha, "%Y-%m-%d")
        return True
    except ValueError:
        return False


# Días entre la fecha del reporte y el vencimiento
def calcular_dias(fecha_vencimiento: str, fecha_reporte: str) -> int:
    vence = datetime.strptime(fecha_vencimiento, "%Y-%m-%d")
    reporte = datetime.strptime(fecha_reporte, "%Y-%m-%d")
    return (vence - reporte).days


# Registrar producto
def registrar_producto() -> None:
    codigo: str = vista.solicitar_codigo()
    if modelo.buscar_producto(codigo) != None:
        vista.mostrar_mensajes("Error: el código ya existe en el catálogo")
        return
    producto: dict = vista.solicitar_datos_producto(codigo)
    if producto["stock"] <= 0 or producto["precio_compra"] <= 0 or producto["precio_venta"] <= 0 or producto["stock_minimo"] <= 0:
        vista.mostrar_mensajes("Error: cantidades y precios deben ser positivos")
    elif producto["iva"] < 0 or producto["iva"] > 13:
        vista.mostrar_mensajes("Error: el IVA debe estar entre 0 y 13")
    elif producto["fecha_vencimiento"] != "N/A" and not fecha_valida(producto["fecha_vencimiento"]):
        vista.mostrar_mensajes("Error: la fecha debe tener el formato AAAA-MM-DD")
    else:
        modelo.registrar_producto(producto)
        vista.mostrar_exito(codigo)


# Actualizar stock
def actualizar_stock() -> None:
    codigo: str = vista.solicitar_codigo()
    if modelo.buscar_producto(codigo) == None:
        vista.mostrar_error(codigo)
        return
    cantidad: int = vista.solicitar_cantidad()
    costo = None
    if vista.confirmar_accion("¿Desea actualizar el costo unitario de compra?: "):
        costo = vista.solicitar_costo()
        if costo <= 0:
            vista.mostrar_mensajes("Error: el costo debe ser positivo")
            return
    if modelo.actualizar_stock(codigo, cantidad, costo):
        vista.mostrar_mensajes("Stock actualizado correctamente")
    else:
        vista.mostrar_mensajes("Error: la cantidad debe ser un entero positivo")


# Realizar venta
def realizar_venta() -> None:
    productos_vendidos: list[dict] = []
    subtotal: float = 0
    monto_iva: float = 0
    seguir: bool = True
    while seguir:
        codigo: str = vista.solicitar_codigo()
        producto = modelo.buscar_producto(codigo)
        if producto == None:
            vista.mostrar_error(codigo)
        elif producto["stock"] <= 0:
            vista.mostrar_mensajes("Sin existencias: no se puede facturar " + producto["nombre"])
        else:
            ya_agregado: int = 0
            for item in productos_vendidos:
                if item["codigo"] == codigo:
                    ya_agregado += item["cantidad"]
            cantidad: int = vista.solicitar_cantidad()
            if cantidad <= 0:
                vista.mostrar_mensajes("Error: la cantidad debe ser mayor a cero")
            elif cantidad > producto["stock"] - ya_agregado:
                vista.mostrar_mensajes("Error: no hay existencias suficientes")
            else:
                subtotal_item: float = cantidad * producto["precio_venta"]
                subtotal += subtotal_item
                monto_iva += subtotal_item * producto["iva"] / 100
                productos_vendidos.append({"codigo": codigo, "nombre": producto["nombre"], "cantidad": cantidad})
        seguir = vista.preguntar_otro_producto()

    if len(productos_vendidos) == 0:
        vista.mostrar_mensajes("No se agregaron productos. Venta cancelada")
        return
    total_compra: float = subtotal + monto_iva
    vista.mostrar_detalle_venta(subtotal, monto_iva, total_compra)
    if vista.confirmar_accion("¿Desea confirmar la venta?: "):
        for item in productos_vendidos:
            modelo.descontar_stock(item["codigo"], item["cantidad"])
        modelo.registrar_venta({"productos_vendidos": productos_vendidos, "subtotal": subtotal, "monto_iva": monto_iva, "total_compra": total_compra})
        vista.mostrar_mensajes("Venta registrada correctamente")
    else:
        vista.mostrar_mensajes("Venta cancelada")


# Generar y consultar alertas
def generar_alertas() -> None:
    fecha_reporte: str = vista.solicitar_fecha_reporte()
    if not fecha_valida(fecha_reporte):
        vista.mostrar_mensajes("Error: la fecha debe tener el formato AAAA-MM-DD")
        return
    alertas: list[dict] = []
    for producto in modelo.listar_productos():
        if producto["stock"] <= producto["stock_minimo"]:
            objetivo: int = producto["stock_minimo"] * 2
            alertas.append({"tipo": "STOCK", "codigo": producto["codigo"], "nombre": producto["nombre"], "stock": producto["stock"], "cantidad_reponer": objetivo - producto["stock"]})
        if producto["fecha_vencimiento"] != "N/A":
            dias: int = calcular_dias(producto["fecha_vencimiento"], fecha_reporte)
            if dias <= 7:
                alertas.append({"tipo": "VENCIMIENTO", "codigo": producto["codigo"], "nombre": producto["nombre"], "dias": dias})
    modelo.guardar_alertas(alertas)
    vista.mostrar_alertas(modelo.listar_alertas())


# Consultar inventario general
def consultar_inventario() -> None:
    vista.mostrar_inventario(modelo.listar_productos())


# Consultar ventas y corte de caja
def consultar_ventas() -> None:
    ventas: list[dict] = modelo.listar_ventas()
    vista.mostrar_resumen_ventas(ventas)
    subtotal: float = 0
    monto_iva: float = 0
    total: float = 0
    for venta in ventas:
        subtotal += venta["subtotal"]
        monto_iva += venta["monto_iva"]
        total += venta["total_compra"]
    vista.mostrar_corte_caja(subtotal, monto_iva, total)


# Filtros, ordenamiento y generación de reporte .txt
def consultar_reportes() -> None:
    opcion: int = -1
    while opcion != 0:
        opcion = vista.mostrar_menu_reportes()
        if opcion == 1:
            categoria: str = vista.solicitar_categoria()
            vista.mostrar_inventario(reportes_ctrl.filtrar_categoria(categoria))
        elif opcion == 2:
            precio_min, precio_max = vista.solicitar_rango_precios()
            if precio_min > precio_max:
                vista.mostrar_mensajes("Error: el precio mínimo no puede ser mayor al máximo")
            else:
                vista.mostrar_inventario(reportes_ctrl.filtrar_precios(precio_min, precio_max))
        elif opcion == 3:
            estado: str = vista.solicitar_estado_stock()
            if estado.lower() not in ["disponible", "bajo", "agotado"]:
                vista.mostrar_mensajes("Error: escriba disponible, bajo o agotado")
            else:
                vista.mostrar_inventario(reportes_ctrl.filtrar_stock(estado))
        elif opcion == 4:
            criterio, descendente = vista.solicitar_criterio_orden()
            if criterio not in ["nombre", "stock", "precio"]:
                vista.mostrar_mensajes("Error: criterio inválido (use nombre, stock o precio)")
            else:
                vista.mostrar_inventario(reportes_ctrl.ordenar_inventario(criterio, descendente))
        elif opcion == 5:
            reportes_ctrl.generar_reporte()
            vista.mostrar_mensajes("Reporte generado correctamente en reporte.txt")
        elif opcion == 0:
            vista.mostrar_mensajes("Volviendo al menú principal...")
        else:
            vista.mostrar_mensajes("Opción inválida. Intente de nuevo.")

            