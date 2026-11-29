
import pytest
import modelo


# Preparar datos temporales
@pytest.fixture(autouse=True)
def preparar_datos(monkeypatch, tmp_path):
    monkeypatch.setattr(modelo, "productos", [])
    monkeypatch.setattr(modelo, "ventas", [])

    monkeypatch.setattr(
        modelo, "archivo_inventario",
        str(tmp_path / "inventario.csv")
    )

    monkeypatch.setattr(
        modelo, "archivo_ventas",
        str(tmp_path / "ventas.csv")
    )


# Producto de ejemplo
def producto_prueba():
    return {
        "codigo": "P001",
        "nombre": "Arroz",
        "categoria": "Alimentos",
        "stock": 20,
        "stock_minimo": 5,
        "precio_compra": 700.0,
        "precio_venta": 1000.0,
        "iva": 13.0,
        "fecha_vencimiento": "N/A"
    }


# Prueba 1: Registrar producto
def test_registrar_producto():
    producto = producto_prueba()

    assert modelo.registrar_producto(producto) is True
    assert modelo.buscar_producto("P001") == producto


# Prueba 2: Evitar duplicados
def test_evitar_duplicados():
    producto = producto_prueba()

    assert modelo.registrar_producto(producto) is True
    assert modelo.registrar_producto(producto) is False
    assert len(modelo.productos) == 1


# Prueba 3: Descontar stock
def test_descontar_stock():
    modelo.registrar_producto(producto_prueba())

    assert modelo.descontar_stock("P001", 5) is True
    assert modelo.buscar_producto("P001")["stock"] == 15


# Prueba 4: Calcular total de una venta
def test_calcular_total_venta():
    modelo.registrar_producto(producto_prueba())

    venta = {
        "productos_vendidos": [
            {
                "codigo": "P001",
                "nombre": "Arroz",
                "cantidad": 2
            }
        ],
        "subtotal": 2000.0,
        "monto_iva": 260.0,
        "total_compra": 2260.0
    }

    assert modelo.registrar_venta(venta) is True

    detalle = modelo.ventas[0]["productos_vendidos"][0]

    assert detalle["subtotal"] == 2000
    assert detalle["impuestos"] == 260
    assert detalle["total"] == 2260


# Prueba 5: Persistencia de datos
def test_persistencia_csv():
    producto = producto_prueba()

    modelo.registrar_producto(producto)
    modelo.productos.clear()
    modelo.cargar_inventario()

    assert modelo.buscar_producto("P001") == producto
    