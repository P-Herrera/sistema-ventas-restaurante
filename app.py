# app.py
# Capa 3 (Vista Web): Sistema de Registro de Ventas Restaurante con Streamlit
from datetime import date
import streamlit as st
from servicios import db
from modelos import Clasificacion, Producto, Cliente, Mozo, Venta, DetalleVenta

st.set_page_config(page_title="Sistema de Ventas Restaurante", page_icon="🍽️", layout="wide")
TASA_COMISION = 0.05  # 5% de comisión

if "carrito" not in st.session_state:
    st.session_state.carrito = []

# ==========================================
# MENÚ LATERAL (NAVEGACIÓN)
# ==========================================
st.sidebar.title("🍽️ Ventas Restaurante")
opcion = st.sidebar.radio(
    "Menú Principal",
    [
        "🏷️ Clasificación y Productos",
        "👥 Clientes",
        "🧑‍💼 Mozos",
        "🛒 Realizar Venta",
        "🧾 Ventas y Detalles",
        "💰 Comisiones",
        "📊 Reportes",
    ],
)

# ==========================================
# 1. CLASIFICACIÓN Y PRODUCTOS
# ==========================================
if opcion == "🏷️ Clasificación y Productos":
    st.header("🏷️ Gestión de Clasificación y Productos")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Ver Inventario", "➕ Registrar Clasificación", "🍽️ Registrar Producto", "✏️ Modificar Nombre"]
    )

    with tab1:
        productos = db.table("productos").select("*").execute().data
        clasificaciones = db.table("clasificaciones").select("*").execute().data
        mapa_clasif = {
            c["id_clasificacion"]: f"{c['tipo_plato']} ({c['dificultad']})" for c in clasificaciones
        }

        if productos:
            filas = [
                {
                    "ID Producto": p["id_prod"],
                    "Producto": p["nombre"],
                    "Clasificación": mapa_clasif.get(p.get("id_clasificacion"), p.get("id_clasificacion", "-")),
                    "PrecioU (S/)": float(p["precio"]),
                    "Stock": int(p["stock"]),
                }
                for p in productos
            ]
            st.dataframe(filas, use_container_width=True)
        else:
            st.info("No hay productos registrados aún.")

    with tab2:
        with st.form("form_clasificacion", clear_on_submit=True):
            id_c = st.text_input("ID Clasificación (Ej. C01)")
            tipo_p = st.selectbox("Tipo de plato", ["Entrada", "Fondo", "Postre", "Bebida"])
            dif = st.selectbox("Dificultad", ["Baja", "Media", "Alta"])
            if st.form_submit_button("Guardar Clasificación"):
                if not id_c.strip():
                    st.warning("Completa el ID de clasificación.")
                else:
                    try:
                        nueva_c = Clasificacion(id_c.strip(), tipo_p, dif)
                        db.table("clasificaciones").insert(nueva_c.to_dict()).execute()
                        st.success(f"✅ Clasificación '{tipo_p}' guardada en Supabase.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿ID repetido?): {e}")

    with tab3:
        clasificaciones = db.table("clasificaciones").select("*").execute().data
        if not clasificaciones:
            st.warning("Primero registra al menos una clasificación en la pestaña anterior.")
        else:
            mapa_sel = {
                f"[{c['id_clasificacion']}] {c['tipo_plato']} - {c['dificultad']}": c["id_clasificacion"]
                for c in clasificaciones
            }
            with st.form("form_producto", clear_on_submit=True):
                id_p = st.text_input("ID Producto (Ej. P001)")
                nom = st.text_input("Nombre del producto / plato")
                clasif_elegida = st.selectbox("Clasificación", list(mapa_sel.keys()))
                pre = st.number_input("Precio unitario S/", min_value=0.01, step=0.50)
                stk = st.number_input("Stock inicial", min_value=0, step=1)
                if st.form_submit_button("Guardar Producto"):
                    if not id_p.strip() or not nom.strip():
                        st.warning("Completa el ID y el nombre.")
                    else:
                        try:
                            nuevo = Producto(
                                id_p.strip(),
                                nom.strip(),
                                float(pre),
                                int(stk),
                                mapa_sel[clasif_elegida],
                            )
                            db.table("productos").insert(nuevo.to_dict()).execute()
                            st.success(f"✅ Producto '{nom}' guardado en Supabase.")
                        except Exception as e:
                            st.error(f"❌ Error (¿ID repetido?): {e}")

    with tab4:
        productos = db.table("productos").select("*").execute().data
        if not productos:
            st.info("No hay productos para modificar.")
        else:
            opciones_prod = {f"[{p['id_prod']}] {p['nombre']}": p for p in productos}
            elegido = st.selectbox("Selecciona el producto a modificar", list(opciones_prod.keys()))
            prod_sel = opciones_prod[elegido]

            nuevo_nombre = st.text_input("Nuevo nombre", value=prod_sel["nombre"])
            if st.button("Actualizar Nombre"):
                if nuevo_nombre.strip():
                    try:
                        db.table("productos").update({"nombre": nuevo_nombre.strip()}).eq(
                            "id_prod", prod_sel["id_prod"]
                        ).execute()
                        st.success(f"✅ Nombre actualizado a '{nuevo_nombre}'.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error al actualizar: {e}")

# ==========================================
# 2. CLIENTES
# ==========================================
elif opcion == "👥 Clientes":
    st.header("👥 Gestión de Clientes")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("➕ Registrar Cliente")
        with st.form("form_cliente", clear_on_submit=True):
            dni = st.text_input("DNI del cliente")
            nom = st.text_input("Nombre completo")
            tipo = st.selectbox("Tipo de cliente", ["Regular", "VIP"])
            if st.form_submit_button("Guardar Cliente"):
                if not dni.strip() or not nom.strip():
                    st.warning("Completa el DNI y el nombre.")
                else:
                    try:
                        nuevo = Cliente(dni.strip(), nom.strip(), tipo)
                        db.table("clientes").insert(nuevo.to_dict()).execute()
                        st.success("✅ Cliente registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿DNI repetido?): {e}")

    with col2:
        st.subheader("📋 Lista de Clientes")
        clientes = db.table("clientes").select("*").execute().data
        if clientes:
            st.dataframe(clientes, use_container_width=True)
        else:
            st.info("No hay clientes registrados.")

# ==========================================
# 3. MOZOS
# ==========================================
elif opcion == "🧑‍💼 Mozos":
    st.header("🧑‍💼 Gestión de Mozos")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("➕ Registrar Mozo")
        with st.form("form_mozo", clear_on_submit=True):
            id_m = st.text_input("ID Mozo (Ej. M01)")
            nom = st.text_input("Nombre completo")
            turno = st.selectbox("Turno", ["Mañana", "Tarde", "Noche"])
            if st.form_submit_button("Guardar Mozo"):
                if not id_m.strip() or not nom.strip():
                    st.warning("Completa el ID y el nombre.")
                else:
                    try:
                        nuevo = Mozo(id_m.strip(), nom.strip(), turno)
                        db.table("mozos").insert(nuevo.to_dict()).execute()
                        st.success("✅ Mozo registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿ID repetido?): {e}")

    with col2:
        st.subheader("📋 Lista de Mozos")
        mozos = db.table("mozos").select("*").execute().data
        if mozos:
            st.dataframe(mozos, use_container_width=True)
        else:
            st.info("No hay mozos registrados.")

# ==========================================
# 4. REALIZAR VENTA (Venta + Detalle + Stock)
# ==========================================
elif opcion == "🛒 Realizar Venta":
    st.header("🛒 Registrar Nueva Venta")

    clientes = db.table("clientes").select("*").execute().data
    mozos = db.table("mozos").select("*").execute().data
    productos = db.table("productos").select("*").gt("stock", 0).execute().data

    if not clientes or not mozos or not productos:
        st.warning("⚠️ Necesitas al menos 1 cliente, 1 mozo y 1 producto con stock para vender.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            nro_venta = st.text_input("N° de Venta (Ej. V001)")
        with c2:
            fecha_sel = st.date_input("Fecha", value=date.today())
            fecha_str = fecha_sel.strftime("%d/%m/%Y")
        with c3:
            map_cli = {f"{c['nombre']} ({c['dni']})": c for c in clientes}
            cli_sel = map_cli[st.selectbox("Cliente", list(map_cli.keys()))]
        with c4:
            map_mozo = {f"{m['nombre']} ({m['id_mozo']})": m for m in mozos}
            mozo_sel = map_mozo[st.selectbox("Mozo", list(map_mozo.keys()))]

        st.divider()
        st.subheader("➕ Agregar productos a la venta")

        en_carrito = {}
        for item in st.session_state.carrito:
            en_carrito[item["id_prod"]] = en_carrito.get(item["id_prod"], 0) + item["cantidad"]

        disponibles = []
        for p in productos:
            restante = int(p["stock"]) - en_carrito.get(p["id_prod"], 0)
            if restante > 0:
                p_copia = p.copy()
                p_copia["stock_disponible"] = restante
                disponibles.append(p_copia)

        if disponibles:
            col_p, col_cant, col_btn = st.columns([3, 1, 1])
            with col_p:
                map_prod = {
                    f"{p['nombre']} - S/{float(p['precio']):.2f} (Disp: {p['stock_disponible']})": p
                    for p in disponibles
                }
                prod_sel = map_prod[st.selectbox("Producto", list(map_prod.keys()))]
            with col_cant:
                cant = st.number_input(
                    "Cantidad", min_value=1, max_value=int(prod_sel["stock_disponible"]), step=1
                )
            with col_btn:
                st.write("")
                st.write("")
                if st.button("Agregar al carrito"):
                    p_unit = float(prod_sel["precio"])
                    total_item = round(p_unit * int(cant), 2)
                    st.session_state.carrito.append(
                        {
                            "id_prod": prod_sel["id_prod"],
                            "nombre": prod_sel["nombre"],
                            "cantidad": int(cant),
                            "precio_unitario": p_unit,
                            "total": total_item,
                            "stock_db": int(prod_sel["stock"]),
                        }
                    )
                    st.rerun()
        else:
            st.info("No quedan más productos con stock disponible.")

        if st.session_state.carrito:
            st.subheader("🧾 Detalle de la Venta")
            st.dataframe(
                [
                    {
                        "Producto": i["nombre"],
                        "Cantidad": i["cantidad"],
                        "PrecioU (S/)": i["precio_unitario"],
                        "Total (S/)": i["total"],
                    }
                    for i in st.session_state.carrito
                ],
                use_container_width=True,
            )

            total_venta = round(sum(i["total"] for i in st.session_state.carrito), 2)
            comision_venta = round(total_venta * TASA_COMISION, 2)

            m1, m2 = st.columns(2)
            m1.metric("TOTAL DE LA VENTA", f"S/ {total_venta:.2f}")
            m2.metric(f"Comisión Mozo ({int(TASA_COMISION * 100)}%)", f"S/ {comision_venta:.2f}")

            b1, b2 = st.columns(2)
            with b1:
                if st.button("✅ Confirmar y Guardar Venta", type="primary"):
                    if not nro_venta.strip():
                        st.warning("Ingresa un Número de Venta antes de guardar.")
                    else:
                        try:
                            nueva_venta = Venta(
                                nro_venta.strip(),
                                fecha_str,
                                cli_sel["dni"],
                                mozo_sel["id_mozo"],
                                total_venta,
                            )
                            db.table("ventas").insert(nueva_venta.to_dict()).execute()

                            stock_descontado = {}
                            for item in st.session_state.carrito:
                                det = DetalleVenta(
                                    nro_venta.strip(),
                                    item["id_prod"],
                                    item["cantidad"],
                                    item["precio_unitario"],
                                    item["total"],
                                )
                                db.table("detalle_venta").insert(det.to_dict()).execute()
                                base_stk = stock_descontado.get(item["id_prod"], item["stock_db"])
                                stock_descontado[item["id_prod"]] = base_stk - item["cantidad"]

                            for id_p, nuevo_stk in stock_descontado.items():
                                db.table("productos").update({"stock": nuevo_stk}).eq(
                                    "id_prod", id_p
                                ).execute()

                            acum = float(mozo_sel.get("ventas_acumuladas") or 0.0)
                            db.table("mozos").update(
                                {"ventas_acumuladas": round(acum + total_venta, 2)}
                            ).eq("id_mozo", mozo_sel["id_mozo"]).execute()

                            st.session_state.carrito = []
                            st.success(f"🎉 Venta {nro_venta} registrada exitosamente.")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Error al registrar la venta: {e}")

            with b2:
                if st.button("🗑️ Vaciar Carrito"):
                    st.session_state.carrito = []
                    st.rerun()

# ==========================================
# 5. VENTAS Y DETALLES
# ==========================================
elif opcion == "🧾 Ventas y Detalles":
    st.header("🧾 Consulta de Ventas y Detalles")
    ventas = db.table("ventas").select("*").execute().data

    if not ventas:
        st.info("No hay ventas registradas aún.")
    else:
        map_v = {
            f"Venta {v['nro_venta']} | Fecha: {v.get('fecha', '-')} | Cliente: {v['dni_cliente']} | Total: S/{float(v['total']):.2f}": v
            for v in ventas
        }
        v_sel = map_v[st.selectbox("Selecciona una venta", list(map_v.keys()))]

        detalles = db.table("detalle_venta").select("*").eq("nro_venta", v_sel["nro_venta"]).execute().data
        productos = db.table("productos").select("id_prod, nombre").execute().data
        mapa_nombres = {p["id_prod"]: p["nombre"] for p in productos}

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("N° Venta", v_sel["nro_venta"])
        c2.metric("Fecha", v_sel.get("fecha", "-"))
        c3.metric("Cliente DNI", v_sel["dni_cliente"])
        c4.metric("Total Venta", f"S/ {float(v_sel['total']):.2f}")

        if detalles:
            tabla_det = [
                {
                    "ID Producto": d["id_prod"],
                    "Producto": mapa_nombres.get(d["id_prod"], d["id_prod"]),
                    "Cantidad": int(d["cantidad"]),
                    "PrecioU (S/)": float(
                        d.get("precio_unitario")
                        or (float(d["total"]) / max(int(d["cantidad"]), 1))
                    ),
                    "Total (S/)": float(d["total"]),
                }
                for d in detalles
            ]
            st.dataframe(tabla_det, use_container_width=True)
        else:
            st.warning("Esta venta no tiene detalles registrados.")

# ==========================================
# 6. COMISIONES DE MOZOS
# ==========================================
elif opcion == "💰 Comisiones":
    st.header(f"💰 Reporte de Comisiones ({int(TASA_COMISION * 100)}%)")
    mozos = db.table("mozos").select("*").execute().data

    if not mozos:
        st.info("No hay mozos registrados.")
    else:
        tabla_com = []
        total_ventas = 0.0
        total_comisiones = 0.0

        for m in mozos:
            ventas_m = float(m.get("ventas_acumuladas") or 0.0)
            comision = round(ventas_m * TASA_COMISION, 2)
            total_ventas += ventas_m
            total_comisiones += comision
            tabla_com.append(
                {
                    "ID": m["id_mozo"],
                    "Mozo": m["nombre"],
                    "Turno": m["turno"],
                    "Ventas Acumuladas (S/)": ventas_m,
                    f"Comisión {int(TASA_COMISION * 100)}% (S/)": comision,
                }
            )

        m1, m2 = st.columns(2)
        m1.metric("Total Ventas Globales", f"S/ {total_ventas:.2f}")
        m2.metric("Total Comisiones a Pagar", f"S/ {total_comisiones:.2f}")

        st.dataframe(tabla_com, use_container_width=True)

# ==========================================
# 7. REPORTES GERENCIALES Y ANALÍTICA
# ==========================================
elif opcion == "📊 Reportes":
    st.header("📊 Reportes del Sistema de Ventas Restaurante")

    ventas = db.table("ventas").select("*").execute().data
    detalles = db.table("detalle_venta").select("*").execute().data
    productos = db.table("productos").select("*").execute().data
    mozos = db.table("mozos").select("*").execute().data

    if not ventas:
        st.info("Aún no hay ventas registradas para generar reportes.")
    else:
        total_ingresos = round(sum(float(v["total"]) for v in ventas), 2)
        total_ventas_cant = len(ventas)
        ticket_promedio = round(total_ingresos / total_ventas_cant, 2)
        total_comisiones = round(total_ingresos * TASA_COMISION, 2)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Ingresos Totales", f"S/ {total_ingresos:.2f}")
        k2.metric("Ventas Emitidas", total_ventas_cant)
        k3.metric("Ticket Promedio", f"S/ {ticket_promedio:.2f}")
        k4.metric(f"Comisiones ({int(TASA_COMISION * 100)}%)", f"S/ {total_comisiones:.2f}")

        st.divider()

        st.subheader("🧑‍💼 Ventas y Comisiones por Mozo")
        mapa_mozo = {m["id_mozo"]: m["nombre"] for m in mozos}
        ventas_por_mozo = {}

        for v in ventas:
            id_m = v["id_mozo"]
            nombre_m = mapa_mozo.get(id_m, id_m)
            ventas_por_mozo[nombre_m] = round(
                ventas_por_mozo.get(nombre_m, 0.0) + float(v["total"]), 2
            )

        reporte_mozos = [
            {
                "Mozo": nombre,
                "Ventas (S/)": monto,
                "Comisión (S/)": round(monto * TASA_COMISION, 2),
            }
            for nombre, monto in sorted(ventas_por_mozo.items(), key=lambda x: x[1], reverse=True)
        ]

        col_t1, col_g1 = st.columns([1.2, 1])
        with col_t1:
            st.dataframe(reporte_mozos, use_container_width=True)
        with col_g1:
            datos_grafico = {fila["Mozo"]: fila["Ventas (S/)"] for fila in reporte_mozos}
            st.bar_chart(datos_grafico)

        st.divider()

        st.subheader("🍽️ Productos Más Vendidos")
        mapa_prod = {p["id_prod"]: p["nombre"] for p in productos}
        resumen_prod = {}

        for d in detalles:
            id_p = d["id_prod"]
            if id_p not in resumen_prod:
                resumen_prod[id_p] = {
                    "ID Producto": id_p,
                    "Producto": mapa_prod.get(id_p, id_p),
                    "Cantidad": 0,
                    "Total (S/)": 0.0,
                }
            resumen_prod[id_p]["Cantidad"] += int(d["cantidad"])
            resumen_prod[id_p]["Total (S/)"] = round(
                resumen_prod[id_p]["Total (S/)"] + float(d["total"]), 2
            )

        ranking_productos = sorted(
            resumen_prod.values(), key=lambda x: x["Total (S/)"], reverse=True
        )

        if ranking_productos:
            st.dataframe(ranking_productos, use_container_width=True)

            encabezados = "ID Producto,Producto,Cantidad,Total (S/)\n"
            filas_csv = "\n".join(
                f"{r['ID Producto']},{r['Producto']},{r['Cantidad']},{r['Total (S/)']:.2f}"
                for r in ranking_productos
            )
            st.download_button(
                label="⬇️ Descargar Reporte de Productos (CSV)",
                data=encabezados + filas_csv,
                file_name="reporte_productos_restaurante.csv",
                mime="text/csv",
            )
        else:
            st.info("No hay detalles de venta registrados.")