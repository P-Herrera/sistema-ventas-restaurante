class Clasificacion:
    def __init__(self, id_clasificacion: str, tipo_plato: str, dificultad: str):
        self.id_clasificacion: str = id_clasificacion
        self.tipo_plato: str = tipo_plato
        self.dificultad: str = dificultad

    def to_dict(self) -> dict:
        return {
            "id_clasificacion": self.id_clasificacion,
            "tipo_plato": self.tipo_plato,
            "dificultad": self.dificultad,
        }


class Producto:
    def __init__(
        self,
        id_prod: str,
        nombre: str,
        precio: float,
        stock: int,
        id_clasificacion: str,
    ):
        self.id_prod: str = id_prod
        self.nombre: str = nombre
        self.precio: float = float(precio)
        self.stock: int = int(stock)
        self.id_clasificacion: str = id_clasificacion

    def actualizar_stock(self, cantidad: int) -> bool:
        cantidad = int(cantidad)
        if cantidad <= self.stock:
            self.stock -= cantidad
            return True
        print(f"Stock insuficiente para {self.nombre}")
        return False

    def to_dict(self) -> dict:
        return {
            "id_prod": self.id_prod,
            "nombre": self.nombre,
            "precio": self.precio,
            "stock": self.stock,
            "id_clasificacion": self.id_clasificacion,
        }


class Cliente:
    def __init__(self, dni: str, nombre: str, tipo: str = "Regular"):
        self.dni: str = dni
        self.nombre: str = nombre
        self.tipo: str = tipo

    def to_dict(self) -> dict:
        return {
            "dni": self.dni,
            "nombre": self.nombre,
            "tipo_cliente": self.tipo,
        }


class Mozo:
    def __init__(self, id_mozo: str, nombre: str, turno: str, ventas_acumuladas: float = 0.0):
        self.id_mozo: str = id_mozo
        self.nombre: str = nombre
        self.turno: str = turno
        self.ventas_acumuladas: float = float(ventas_acumuladas)

    def sumar_venta(self, monto: float) -> None:
        self.ventas_acumuladas += float(monto)

    def to_dict(self) -> dict:
        return {
            "id_mozo": self.id_mozo,
            "nombre": self.nombre,
            "turno": self.turno,
            "ventas_acumuladas": self.ventas_acumuladas,
        }


class DetalleVenta:
    def __init__(
        self,
        nro_venta: str,
        id_prod: str,
        cantidad: int,
        precio_unitario: float,
        total: float,
    ):
        self.nro_venta: str = nro_venta
        self.id_prod: str = id_prod
        self.cantidad: int = int(cantidad)
        self.precio_unitario: float = float(precio_unitario)
        self.total: float = float(total)

    def to_dict(self) -> dict:
        return {
            "nro_venta": self.nro_venta,
            "id_prod": self.id_prod,
            "cantidad": self.cantidad,
            "precio_unitario": self.precio_unitario,
            "total": self.total,
        }


class Venta:
    def __init__(
        self,
        nro_venta: str,
        fecha: str,
        dni_cliente: str,
        id_mozo: str,
        total: float = 0.0,
    ):
        self.nro_venta: str = nro_venta
        self.fecha: str = fecha
        self.dni_cliente: str = dni_cliente
        self.id_mozo: str = id_mozo
        self.total: float = float(total)

    def to_dict(self) -> dict:
        return {
            "nro_venta": self.nro_venta,
            "fecha": self.fecha,
            "dni_cliente": self.dni_cliente,
            "id_mozo": self.id_mozo,
            "total": self.total,
        }