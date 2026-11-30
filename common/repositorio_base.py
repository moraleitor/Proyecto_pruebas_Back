"""
Repositorio base: la capa que habla directamente con la base de datos.

Todos los repositorios de TravelMate (viajes, destinos, actividades, gastos,
sitios culturales y notas) comparten las mismas operaciones. Para no repetir
código, esas operaciones viven aquí y cada repositorio solo indica de qué modelo
se trata y cómo se llega hasta el dueño del registro.
"""


class RepositorioBase:
    """
    Esta clase sirve para:
    1. Consultar, crear, actualizar y desactivar registros de un modelo.
    2. Devolver únicamente registros activos que pertenezcan al usuario que consulta.
    3. Ocultar los registros cuyo viaje (o destino) padre esté inactivo.
    """

    # Modelo de Django con el que trabaja el repositorio (lo define cada hijo)
    modelo = None

    # Camino de relaciones hasta el usuario dueño, por ejemplo "usuario" o "viaje__usuario"
    ruta_propietario = ""

    # Relaciones que se traen en la misma consulta para evitar consultas de más
    relaciones = ()

    # Campos "activo" de los padres que también deben ser verdaderos, por ejemplo "viaje__activo"
    padres_activos = ()

    def _consulta_base(self, usuario_id):
        """
        Este método sirve para armar la consulta que todos los demás reutilizan:
        solo registros activos, del usuario indicado y con sus padres activos.
        """
        # Condiciones mínimas: el registro está activo y pertenece al usuario
        condiciones = {"activo": True, self.ruta_propietario: usuario_id}
        # Se agrega la condición de que cada padre también esté activo
        for campo in self.padres_activos:
            condiciones[campo] = True
        # Se aplican las condiciones sobre todos los registros del modelo
        consulta = self.modelo.objects.filter(**condiciones)
        # Si hay relaciones declaradas, se cargan junto con el registro
        if self.relaciones:
            consulta = consulta.select_related(*self.relaciones)
        # Se devuelve la consulta lista para seguir filtrándola
        return consulta

    def listar(self, usuario_id, **filtros):
        """
        Este método sirve para listar los registros activos del usuario,
        con la posibilidad de filtrar por un padre (por ejemplo viaje=3).
        """
        # Se parte de la consulta que ya respeta dueño y estado activo
        consulta = self._consulta_base(usuario_id)
        # Cada filtro recibido se convierte en una condición sobre la clave foránea
        for campo, valor in filtros.items():
            consulta = consulta.filter(**{f"{campo}_id": valor})
        # Se ordena por la clave primaria para que el resultado sea predecible
        return consulta.order_by("pk")

    def obtener_por_id(self, id, usuario_id):
        """
        Este método sirve para buscar un solo registro por su id,
        pero solo si está activo y es del usuario. Si no, devuelve None.
        """
        # first() devuelve el primer resultado o None cuando no hay ninguno
        return self._consulta_base(usuario_id).filter(pk=id).first()

    def crear(self, **datos):
        """
        Este método sirve para insertar un registro nuevo con los datos recibidos.
        """
        # create() arma el objeto y lo guarda en la base de datos
        return self.modelo.objects.create(**datos)

    def actualizar(self, id, **datos):
        """
        Este método sirve para modificar los campos recibidos de un registro.
        Devuelve el registro actualizado o None si no existe.
        """
        # Se busca el registro por su clave primaria
        objeto = self.modelo.objects.filter(pk=id).first()
        # Si no existe no hay nada que actualizar
        if objeto is None:
            return None
        # Se copia cada dato recibido al objeto
        for campo, valor in datos.items():
            setattr(objeto, campo, valor)
        # Se guardan los cambios en la base de datos
        objeto.save()
        # Se devuelve el objeto ya actualizado
        return objeto

    def desactivar(self, id):
        """
        Este método sirve para el borrado lógico: no elimina el registro,
        solo pone activo=False. Devuelve True si algo cambió.
        """
        # update() devuelve cuántas filas se modificaron
        filas = self.modelo.objects.filter(pk=id).update(activo=False)
        # Si se modificó al menos una fila, la desactivación funcionó
        return filas > 0
