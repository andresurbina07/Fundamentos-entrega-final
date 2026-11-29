import os
import modelo


# Filtrar productos por categoría
def filtrar_categoria(categoria: str) -> list[dict]:
    productos = modelo.listar_productos()
    resultado = []

    for producto in productos:
        if producto["categoria"].lower() == categoria.lower():
            resultado.append(producto)

    return resultado


# Filtrar por rango de precios
def filtrar_precios(precio_min: float, precio_max: float) -> list[dict]:
    productos = modelo.listar_productos()
    resultado = []

    for producto in productos:
        if precio_min <= producto["precio_venta"] <= precio_max:
            resultado.append(producto)

    return resultado


# Filtrar por estado de stock
def filtrar_stock(estado: str) -> list[dict]:
    productos = modelo.listar_productos()
    resultado = []
    estado = estado.lower()

    for producto in productos:
        stock = producto["stock"]
        minimo = producto["stock_minimo"]

        if estado == "agotado" and stock == 0:
            resultado.append(producto)
        elif estado == "bajo" and 0 < stock <= minimo:
            resultado.append(producto)
        elif estado == "disponible" and stock > minimo:
            resultado.append(producto)

    return resultado


# Ordenar el inventario
def ordenar_inventario(criterio: str, descendente: bool = False) -> list[dict]:
    productos = modelo.listar_productos()

    if criterio == "nombre":
        return sorted(productos, key=lambda producto: producto["nombre"].lower(), reverse=descendente)
    elif criterio == "stock":
        return sorted(productos, key=lambda producto: producto["stock"], reverse=descendente)
    elif criterio == "precio":
        return sorted(productos, key=lambda producto: producto["precio_venta"], reverse=descendente)

    return productos


# Resumen de inventario
def resumen_inventario() -> dict:
    productos = modelo.listar_productos()

    total_productos = len(productos)
    total_unidades = 0
    valor_inventario = 0.0

    for producto in productos:
        total_unidades += producto["stock"]
        valor_inventario += producto["stock"] * producto["precio_compra"]

    resumen = {
        "total_productos": total_productos,
        "total_unidades": total_unidades,
        "disponibles": len(filtrar_stock("disponible")),
        "stock_bajo": len(filtrar_stock("bajo")),
        "agotados": len(filtrar_stock("agotado")),
        "valor_inventario": valor_inventario,
    }

    return resumen


# Resumen de ventas
def resumen_ventas() -> dict:
    ventas = modelo.listar_ventas()

    subtotal = 0.0
    monto_iva = 0.0
    total = 0.0

    for venta in ventas:
        subtotal += venta["subtotal"]
        monto_iva += venta["monto_iva"]
        total += venta["total_compra"]

    resumen = {
        "cantidad_ventas": len(ventas),
        "subtotal": subtotal,
        "monto_iva": monto_iva,
        "total": total,
    }

    return resumen


# Reporte en texto plano (.txt)
def generar_reporte() -> None:
    inventario = resumen_inventario()
    ventas = resumen_ventas()

    reporte = f"""REPORTE GENERAL
--------------------------------------------------
RESUMEN DEL INVENTARIO
Productos registrados: {inventario['total_productos']}
Unidades totales: {inventario['total_unidades']}
Productos disponibles: {inventario['disponibles']}
Productos con bajo stock: {inventario['stock_bajo']}
Productos agotados: {inventario['agotados']}
Valor del inventario: {inventario['valor_inventario']:.2f}

RESUMEN DE VENTAS
Cantidad de ventas: {ventas['cantidad_ventas']}
Subtotal acumulado: {ventas['subtotal']:.2f}
IVA recaudado: {ventas['monto_iva']:.2f}
Total vendido: {ventas['total']:.2f}
"""
    ruta_reporte = "datos/reporte.txt" if os.path.isdir("datos") else "reporte.txt"
    with open(ruta_reporte, "w", encoding="utf-8") as archivo:
        archivo.write(reporte)