import controlador
import modelo
import vista


def main() -> None:
    modelo.cargar_datos()
    opcion: int = -1

    while not (opcion == 0):
        opcion = vista.mostrar_menu_principal()

        if opcion == 1:
            controlador.registrar_producto()
        elif opcion == 2:
            controlador.actualizar_stock()
        elif opcion == 3:
            controlador.realizar_venta()
        elif opcion == 4:
            controlador.generar_alertas()
        elif opcion == 5:
            controlador.consultar_inventario()
        elif opcion == 6:
            controlador.consultar_ventas()
        elif opcion == 7:
            controlador.consultar_reportes()
        elif opcion == 0:
            vista.mostrar_mensajes("Muchas gracias por utilizar el sistema. ¡Hasta luego!")
        else:
            vista.mostrar_mensajes("Opción inválida. Intente de nuevo.")


if __name__ == "__main__":
    main()