from io import BytesIO
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
from schemas import EsteticaSchema
from utils.estilo import aplicar_estilo, aplicar_marca_agua

class BaseGrafico(ABC):
    PROYECCION = None                  # 'polar' u otra proyeccion; None = cartesiano
    KWARGS_LEYENDA = {"loc": "best"}   # posicion de la leyenda; cada graficador puede sobrescribirla

    def __init__(self, estilo: EsteticaSchema):
        self.estilo = estilo 
        self.props_tipograficas = aplicar_estilo(grid=True)

    @abstractmethod
    def plot(self, ax: plt.Axes, peticion) -> None:
        """ 
        Metodo abstracto que implementacion cada grafocador especializado
        """
        pass

    def configurar_ejes(self, ax: plt.Axes) -> None:
        """
        Método concreto: Aplica las tipografías asignadas por rol (titulo, etiquetas, leyenda).
        """
        if self.estilo.titulo:
            ax.set_title(
                self.estilo.titulo,
                fontproperties=self.props_tipograficas["titulo"],
                pad=15
            )
        if self.estilo.xlabel:
            ax.set_xlabel(
                self.estilo.xlabel,
                fontproperties=self.props_tipograficas["etiquetas"]
            )
        if self.estilo.ylabel:
            ax.set_ylabel(
                self.estilo.ylabel,
                fontproperties=self.props_tipograficas["etiquetas"]
            )
        if self.estilo.leyenda:
            handles, labels = ax.get_legend_handles_labels()
            if handles:
                ax.legend(prop=self.props_tipograficas["leyenda"], **self.KWARGS_LEYENDA)

    def _aplicar_marca_agua(self, fig: plt.Figure) -> None:
        """
        Se delega el trabajo de logos a las funciones especializadas en marca_agua.py
        """
        opcion_marca = self.estilo.tipo_marca_agua
        if opcion_marca is None:
            return
        aplicar_marca_agua(fig, modo=opcion_marca)

    @classmethod
    def dibujar(cls, peticion) -> bytes:
        """
        Punto de entrada usado por api/router.py: crea el graficador con la estetica de la peticion y la dibuja.
        """
        return cls(estilo=peticion.estetica).render(peticion)

    def render(self, peticion) -> bytes:
        """
        El 'Template Method' controla el flujo exacto de dibujo.
        Garantiza que todas las salidas de la API sean idénticas en estructura de acuerdo a la identidad DIMAR.
        Retorna el PNG en memoria; la figura se cierra aunque el dibujo falle.
        """
        fig, ax = plt.subplots(subplot_kw={"projection": self.PROYECCION})
        try:
            self.plot(ax, peticion)

            self.configurar_ejes(ax)

            fig.tight_layout()

            self._aplicar_marca_agua(fig)

            buffer = BytesIO()
            fig.savefig(buffer, format="png")
            return buffer.getvalue()
        finally:
            plt.close(fig)