from eii_utils import mostrar_menu, leer_booleano, leer_texto, leer_entero, leer_flotante


# Mostrar menú principal
def mostrar_menu_principal() -> int:
    opciones: list[str] = [
        "Registrar producto",
        "Actualizar stock",
        "Realizar venta",
        "Generar y consultar alertas",
        "Consultar inventario general",
        "Consultar ventas y corte de caja",
        "Filtros, ordenamiento y reporte (.txt)",
    ]
    opcion: int = mostrar_menu("MENÚ PRINCIPAL", opciones)
    return opcion


# Mostrar mensajes de éxito y de error
def mostrar_exito(codigo: str) -> None:
    print(f"Producto registrado exitosamente con el código {codigo}")


def mostrar_error(codigo: str) -> None:
    print(f"Error: el código ingresado {codigo} no existe en el catálogo")


# Mostrar mensajes
def mostrar_mensajes(mensaje: str) -> None:
    print(mensaje)


# Confirmar acciones
def confirmar_accion(mensaje: str) -> bool:
    confirmacion: bool = leer_booleano(mensaje)
    return confirmacion


# FUNCIONALIDAD 1: Registrar producto
def solicitar_codigo() -> str:
    codigo: str = leer_texto("Digite el código del producto: ")
    return codigo


def solicitar_datos_producto(codigo: str) -> dict:
    nombre: str = leer_texto("Digite el nombre del producto: ")
    categoria: str = leer_texto("Indique la categoría del producto: ")
    stock: int = leer_entero("Digite la cantidad de stock: ")
    stock_minimo: int = leer_entero("Digite el stock mínimo: ")
    precio_compra: float = leer_flotante("Digite el precio de compra: ")
    precio_venta: float = leer_flotante("Digite el precio de venta: ")
    iva: float = leer_flotante("Digite el porcentaje del IVA: ")
    fecha_vencimiento: str = leer_texto("Indique la fecha de vencimiento (AAAA-MM-DD o N/A): ")

    producto: dict = {
        "codigo": codigo,
        "nombre": nombre,
        "categoria": categoria,
        "stock": stock,
        "stock_minimo": stock_minimo,
        "precio_compra": precio_compra,
        "precio_venta": precio_venta,
        "iva": iva,
        "fecha_vencimiento": fecha_vencimiento,
    }

    return producto


# FUNCIONALIDAD 2: Actualizar Stock
def solicitar_cantidad() -> int:
    cantidad: int = leer_entero("Digite la cantidad: ")
    return cantidad


def solicitar_costo() -> float:
    costo: float = leer_flotante("Digite el nuevo precio de compra unitario: ")
    return costo


# FUNCIONALIDAD 3: Realizar venta
def preguntar_otro_producto() -> bool:
    respuesta: bool = leer_booleano("¿Desea agregar otro producto?: ")
    return respuesta


def mostrar_detalle_venta(subtotal: float, monto_iva: float, total_compra: float) -> None:
    print("Detalle de Venta")
    print("Subtotal:", subtotal)
    print("Monto del IVA:", monto_iva)
    print("Total de la compra:", total_compra)


# FUNCIONALIDAD 4: Generar y consultar alertas
def solicitar_fecha_reporte() -> str:
    fecha_reporte: str = leer_texto("Ingrese la fecha del reporte (AAAA-MM-DD): ")
    return fecha_reporte


def mostrar_alertas(alertas: list[dict]) -> None:
    print("Alertas")

    if len(alertas) == 0:
        print("No se encontraron alertas")

    for alerta in alertas:
        print("--------------------")
        print("Tipo de alerta:", alerta["tipo"])
        print("Código:", alerta["codigo"])
        print("Producto:", alerta["nombre"])

        if alerta["tipo"] == "STOCK":
            print("Stock actual:", alerta["stock"])
            print("Cantidad a reponer:", alerta["cantidad_reponer"])
        elif alerta["tipo"] == "VENCIMIENTO":
            print("Días para el vencimiento:", alerta["dias"])


# FUNCIONALIDAD 5: Consultar inventario general
def mostrar_inventario(productos: list[dict]) -> None:
    print("INVENTARIO GENERAL")
    print(f"{'Código':<10} | {'Producto':<22} | {'Categoría':<17} | {'Stock':<8} | {'Precio Venta':<14} | {'Precio Compra':<14} | {'Vencimiento':<12} | {'IVA':<6}")
    print("-" * 115)

    if len(productos) == 0:
        print("No hay productos registrados")

    for producto in productos:
        print(f"{producto['codigo']:<10} | {producto['nombre']:<22} | {producto['categoria']:<17} | {producto['stock']:<8} | {producto['precio_venta']:<14} | {producto['precio_compra']:<14} | {producto['fecha_vencimiento']:<12} | {producto['iva']:<6}")

        if producto["stock"] <= producto["stock_minimo"]:
            print("  -> ALERTA: STOCK BAJO")


# FUNCIONALIDAD 6: Consultar ventas y corte de caja
def mostrar_resumen_ventas(ventas: list[dict]) -> None:
    print("RESUMEN DE VENTAS")

    if len(ventas) == 0:
        print("No hay ventas registradas")

    for venta in ventas:
        print("--------------------------")
        print("Factura #", venta.get("numero", "N/A"), "| Fecha:", venta.get("fecha", "N/A"))
        print("Código | Producto | Cantidad")

        for item in venta["productos_vendidos"]:
            print(item["codigo"], "|", item["nombre"], "|", item["cantidad"])
        print("Total de la venta:", venta["total_compra"])


def mostrar_corte_caja(subtotal: float, monto_iva: float, total: float) -> None:
    print("CORTE DE CAJA")
    print("Subtotal acumulado:", subtotal)
    print("IVA recaudado:", monto_iva)
    print("Total acumulado:", total)


# FUNCIONALIDAD 7: Filtros, ordenamiento y reporte (.txt)
def mostrar_menu_reportes() -> int:
    opciones: list[str] = [
        "Filtrar por categoría",
        "Filtrar por rango de precios",
        "Filtrar por estado de stock (disponible, bajo, agotado)",
        "Ordenar inventario (nombre, stock o precio)",
        "Generar archivo reporte.txt",
    ]
    opcion: int = mostrar_menu("FILTROS, ORDENAMIENTO Y REPORTE", opciones)
    return opcion


def solicitar_categoria() -> str:
    return leer_texto("Digite la categoría a buscar: ")


def solicitar_rango_precios() -> tuple[float, float]:
    precio_min: float = leer_flotante("Digite el precio mínimo de venta: ")
    precio_max: float = leer_flotante("Digite el precio máximo de venta: ")
    return precio_min, precio_max


def solicitar_estado_stock() -> str:
    return leer_texto("Indique el estado (disponible, bajo o agotado): ")


def solicitar_criterio_orden() -> tuple[str, bool]:
    criterio: str = leer_texto("Ordenar por (nombre, stock o precio): ").lower()
    descendente: bool = leer_booleano("¿Ordenar de forma descendente (mayor a menor)?: ")
    return criterio, descendente