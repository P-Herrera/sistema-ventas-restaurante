from modelos import Clasificacion, Producto, Cliente, Mozo, DetalleVenta, Venta
from servicios import db, pedir_texto, pedir_entero, pedir_float, seleccionar_de_lista


def registrar_clasificacion() -> None:
    print("\n--- REGISTRAR CLASIFICACIÓN ---")
    id_clasif = pedir_texto("Ingrese el ID de clasificación (Ej. C01): ")
    tipo_plato = pedir_texto("Ingrese el tipo de plato (Entrada/Fondo/Postre/Bebida): ")
    dificultad = pedir_texto("Ingrese la dificultad (Baja/Media/Alta): ")

    try:
        nueva = Clasificacion(id_clasif, tipo_plato, dificultad)
        db.table("clasificaciones").insert(nueva.to_dict()).execute()
        print("Clasificación registrada correctamente en Supabase.")
    except Exception as e:
        print(f"No se pudo guardar la clasificación: {e}")


def registrar_producto() -> None:
    print("\n--- REGISTRAR PRODUCTO ---")
    clasificaciones = db.table("clasificaciones").select("*").execute().data
    if not clasificaciones:
        print("Debe registrar al menos una clasificación primero.")
        return

    clasif = seleccionar_de_lista(
        "SELECCIONE LA CLASIFICACIÓN",
        clasificaciones,
        lambda c: f"[{c['id_clasificacion']}] {c['tipo_plato']} | Dificultad: {c['dificultad']}",
    )
    if not clasif:
        return

    id_prod = pedir_texto("Ingrese el código del producto: ")
    existente = db.table("productos").select("id_prod").eq("id_prod", id_prod).execute().data
    if existente:
        print("Ya existe un producto con ese código.")
        return

    nombre = pedir_texto("Ingrese el nombre del producto: ")
    precio = pedir_float("Ingrese el precio unitario: ", minimo=0.1)
    stock = pedir_entero("Ingrese el stock inicial: ", minimo=0)

    try:
        nuevo = Producto(id_prod, nombre, precio, stock, clasif["id_clasificacion"])
        db.table("productos").insert(nuevo.to_dict()).execute()
        print("Producto registrado correctamente en Supabase.")
    except Exception as e:
        print(f"No se pudo guardar el producto: {e}")


def mostrar_productos() -> None:
    print("\n--- LISTA DE PRODUCTOS ---")
    productos = db.table("productos").select("*").execute().data
    if not productos:
        print("No hay productos registrados.")
        return

    clasificaciones = db.table("clasificaciones").select("*").execute().data
    mapa_clasif = {
        c["id_clasificacion"]: f"{c['tipo_plato']} ({c['dificultad']})" for c in clasificaciones
    }

    for p in productos:
        clasif_texto = mapa_clasif.get(p.get("id_clasificacion"), p.get("id_clasificacion", "-"))
        print(
            f"Código: {p['id_prod']} | Producto: {p['nombre']} | "
            f"Clasificación: {clasif_texto} | Precio: S/{float(p['precio']):.2f} | Stock: {p['stock']}"
        )


def registrar_mozo() -> None:
    print("\n--- REGISTRAR MOZO ---")
    id_mozo = pedir_texto("Ingrese el ID del mozo: ")
    existente = db.table("mozos").select("id_mozo").eq("id_mozo", id_mozo).execute().data
    if existente:
        print("Ya existe un mozo con ese ID.")
        return

    nombre = pedir_texto("Ingrese el nombre del mozo: ")
    turno = pedir_texto("Ingrese el turno (Mañana/Tarde): ")

    try:
        nuevo = Mozo(id_mozo, nombre, turno, 0.0)
        db.table("mozos").insert(nuevo.to_dict()).execute()
        print("Mozo registrado correctamente en Supabase.")
    except Exception as e:
        print(f"No se pudo guardar el mozo: {e}")


def mostrar_mozos() -> None:
    print("\n--- LISTA DE MOZOS ---")
    mozos = db.table("mozos").select("*").execute().data
    if not mozos:
        print("No hay mozos registrados.")
        return

    for m in mozos:
        print(
            f"ID: {m['id_mozo']} | Nombre: {m['nombre']} | "
            f"Turno: {m['turno']} | Ventas acumuladas: S/{float(m.get('ventas_acumuladas') or 0.0):.2f}"
        )


def registrar_venta() -> None:
    print("\n--- REGISTRAR VENTA ---")
    productos = db.table("productos").select("*").gt("stock", 0).execute().data
    mozos = db.table("mozos").select("*").execute().data

    if not productos:
        print("Debe registrar productos con stock primero.")
        return
    if not mozos:
        print("Debe registrar al menos un mozo primero.")
        return

    ventas_existentes = db.table("ventas").select("nro_venta").execute().data
    nro_venta = "V" + str(len(ventas_existentes) + 1).zfill(5)
    fecha = pedir_texto("Ingrese la fecha (dd/mm/aaaa): ")

    cli_nombre = pedir_texto("Nombre del cliente: ")
    cli_dni = pedir_texto("DNI del cliente: ")
    cliente = Cliente(cli_dni, cli_nombre, "Regular")

    try:
        cliente_bd = db.table("clientes").select("dni").eq("dni", cli_dni).execute().data
        if not cliente_bd:
            db.table("clientes").insert(cliente.to_dict()).execute()
    except Exception as e:
        print(f"Advertencia al registrar cliente: {e}")

    mozo_sel = seleccionar_de_lista(
        "SELECCIONE EL MOZO QUE ATIENDE",
        mozos,
        lambda m: f"ID: {m['id_mozo']} | Nombre: {m['nombre']} | Turno: {m['turno']}",
    )
    if not mozo_sel:
        print("Mozo no encontrado. Venta cancelada.")
        return

    mozo_obj = Mozo(
        mozo_sel["id_mozo"],
        mozo_sel["nombre"],
        mozo_sel["turno"],
        float(mozo_sel.get("ventas_acumuladas") or 0.0),
    )

    carrito: list[dict] = []
    total_venta = 0.0

    while True:
        disponibles = [p for p in productos if int(p["stock"]) > 0]
        if not disponibles:
            print("No hay más productos con stock disponible.")
            break

        prod_sel = seleccionar_de_lista(
            "SELECCIONE UN PRODUCTO",
            disponibles,
            lambda p: f"[{p['id_prod']}] {p['nombre']} | Precio: S/{float(p['precio']):.2f} | Stock: {p['stock']}",
        )
        if not prod_sel:
            break

        cantidad = pedir_entero("Ingrese la cantidad: ", minimo=1)
        if cantidad > int(prod_sel["stock"]):
            print(f"Stock insuficiente para {prod_sel['nombre']}")
        else:
            precio_u = float(prod_sel["precio"])
            subtotal = round(precio_u * cantidad, 2)
            prod_sel["stock"] = int(prod_sel["stock"]) - cantidad
            total_venta = round(total_venta + subtotal, 2)

            carrito.append(
                {
                    "id_prod": prod_sel["id_prod"],
                    "nombre": prod_sel["nombre"],
                    "cantidad": cantidad,
                    "precio_unitario": precio_u,
                    "total": subtotal,
                    "stock_nuevo": prod_sel["stock"],
                }
            )
            print("Producto agregado a la venta.")

        opcion = pedir_texto("¿Desea agregar otro producto? (s/n): ").lower()
        if opcion != "s":
            break

    if not carrito:
        print("No se registró ninguna venta.")
        return

    try:
        venta_obj = Venta(nro_venta, fecha, cliente.dni, mozo_obj.id_mozo, total_venta)
        db.table("ventas").insert(venta_obj.to_dict()).execute()

        for item in carrito:
            detalle_obj = DetalleVenta(
                nro_venta,
                item["id_prod"],
                item["cantidad"],
                item["precio_unitario"],
                item["total"],
            )
            db.table("detalle_venta").insert(detalle_obj.to_dict()).execute()
            db.table("productos").update({"stock": item["stock_nuevo"]}).eq("id_prod", item["id_prod"]).execute()

        mozo_obj.sumar_venta(total_venta)
        db.table("mozos").update({"ventas_acumuladas": round(mozo_obj.ventas_acumuladas, 2)}).eq(
            "id_mozo", mozo_obj.id_mozo
        ).execute()

        print("\n" + "=" * 50)
        print(f"VENTA NRO: {nro_venta}")
        print(f"Fecha: {fecha}")
        print(f"Cliente: {cliente.nombre} ({cliente.dni})")
        print(f"Mozo: {mozo_obj.nombre} (Turno {mozo_obj.turno})")
        print("-" * 50)
        print("CANT | PRODUCTO        | P.UNIT   | TOTAL")
        for d in carrito:
            print(
                f"{d['cantidad']:<4} | {d['nombre']:<15} | "
                f"S/{d['precio_unitario']:<6.2f} | S/{d['total']:.2f}"
            )
        print("-" * 50)
        print(f"TOTAL DE LA VENTA: S/ {total_venta:.2f}")
        print("=" * 50)

    except Exception as e:
        print(f"Error al guardar la venta en Supabase: {e}")


def listar_ventas() -> None:
    print("\n--- LISTA DE VENTAS ---")
    ventas = db.table("ventas").select("*").execute().data
    if not ventas:
        print("No hay ventas registradas.")
        return

    productos = db.table("productos").select("id_prod, nombre").execute().data
    mapa_prod = {p["id_prod"]: p["nombre"] for p in productos}

    for v in ventas:
        detalles = db.table("detalle_venta").select("*").eq("nro_venta", v["nro_venta"]).execute().data
        print("\n" + "=" * 50)
        print(f"VENTA NRO: {v['nro_venta']}")
        print(f"Fecha: {v.get('fecha', '-')}")
        print(f"Cliente DNI: {v['dni_cliente']} | Mozo ID: {v['id_mozo']}")
        print("-" * 50)
        for d in detalles:
            nom_prod = mapa_prod.get(d["id_prod"], d["id_prod"])
            p_u = float(d.get("precio_unitario") or (float(d["total"]) / max(int(d["cantidad"]), 1)))
            print(f"{d['cantidad']} x {nom_prod} | P.Unit: S/{p_u:.2f} | Total: S/{float(d['total']):.2f}")
        print("-" * 50)
        print(f"TOTAL DE LA VENTA: S/ {float(v['total']):.2f}")
        print("=" * 50)


def mostrar_total_general() -> None:
    print("\n--- TOTAL GENERAL DE VENTAS ---")
    ventas = db.table("ventas").select("*").execute().data
    if not ventas:
        print("No hay ventas registradas.")
        return

    total_general = sum(float(v["total"]) for v in ventas)
    mozos = db.table("mozos").select("*").execute().data

    print(f"Cantidad de ventas: {len(ventas)}")
    print(f"Total general: S/ {total_general:.2f}")
    print("\nVentas acumuladas por mozo:")
    for m in mozos:
        print(f"- {m['nombre']}: S/ {float(m.get('ventas_acumuladas') or 0.0):.2f}")


if __name__ == "__main__":
    while True:
        print("\n--- SISTEMA DE RESTAURANTE ---")
        print("1. Registrar clasificación")
        print("2. Registrar producto")
        print("3. Mostrar productos")
        print("4. Registrar mozo")
        print("5. Mostrar mozos")
        print("6. Registrar venta")
        print("7. Listar ventas")
        print("8. Mostrar total general")
        print("9. Salir")

        opcion = pedir_texto("Seleccione una opción: ")

        if opcion == "1":
            registrar_clasificacion()
        elif opcion == "2":
            registrar_producto()
        elif opcion == "3":
            mostrar_productos()
        elif opcion == "4":
            registrar_mozo()
        elif opcion == "5":
            mostrar_mozos()
        elif opcion == "6":
            registrar_venta()
        elif opcion == "7":
            listar_ventas()
        elif opcion == "8":
            mostrar_total_general()
        elif opcion == "9":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción inválida. Intente de nuevo.")