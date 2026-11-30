"""
Servicio base: la capa donde viven las reglas de negocio.

El servicio recibe las peticiones ya validadas por el serializer, aplica las
reglas del proyecto y se apoya en el repositorio para leer o guardar datos.
Aquí están las operaciones comunes; cada servicio agrega las suyas.
"""


class ServicioBase:
    """
    Esta clase sirve para:
    1. Listar, consultar y desactivar registros del usuario autenticado.
    2. Ofrecer ayudas comunes para comprobar que un viaje o destino sea del usuario.
    3. Servir de molde para los servicios de cada módulo.
    """

    # Clase del repositorio que usa este servicio (la define cada hijo)
    clase_repositorio = None

    def __init__(self, repositorio=None):
        """
        Este método sirve para crear el servicio. Si no se entrega un repositorio
        se crea uno nuevo; así en las pruebas se puede reemplazar fácilmente.
        """
        # Se guarda el repositorio recibido o uno nuevo de la clase configurada
        self.repositorio = repositorio or self.clase_repositorio()

    # ------------------------- Consultas -------------------------

    def listar(self, usuario, **filtros):
        """
        Este método sirve para listar los registros activos del usuario.
        """
        # Se pide al repositorio la lista usando el id del usuario
        return self.repositorio.listar(usuario.pk, **filtros)

    def obtener(self, usuario, id):
        """
        Este método sirve para consultar un registro del usuario por su id.
        """
        # Devuelve el registro o None si no existe o no es suyo
        return self.repositorio.obtener_por_id(id, usuario.pk)

    # ------------------------- Borrado lógico -------------------------

    def desactivar(self, usuario, id):
        """
        Este método sirve para eliminar de forma lógica un registro del usuario.
        Devuelve False si el registro no existe o no le pertenece.
        """
        # Primero se comprueba que el registro exista y sea del usuario
        if self.obtener(usuario, id) is None:
            return False
        # Si existe, se marca como inactivo
        return self.repositorio.desactivar(id)

    # ------------------------- Ayudas para las reglas -------------------------

    def exigir_propio(self, repositorio, usuario, objeto, mensaje):
        """
        Este método sirve para confirmar que un objeto padre (viaje o destino)
        existe, está activo y es del usuario. Si no, lanza un error con el mensaje.
        """
        # Se busca el padre usando el repositorio que corresponde y el id del usuario
        propio = repositorio.obtener_por_id(objeto.pk, usuario.pk)
        # Si no apareció, no existe, está inactivo o es de otra persona
        if propio is None:
            raise ValueError(mensaje)
        # Se devuelve el padre ya verificado
        return propio

    def exigir_mismo_padre(self, existente, datos, campo, mensaje):
        """
        Este método sirve para impedir que un registro se cambie de padre
        (por ejemplo, mover una actividad a otro viaje) al actualizarlo.
        """
        # Solo importa si el campo viene en los datos de la actualización
        if campo in datos and datos[campo].pk != getattr(existente, f"{campo}_id"):
            raise ValueError(mensaje)
