"""Patrones de diseño (herencia y polimorfismo) para la app Fitness"""

class CalculadoraRendimiento:
    """Clase base para calcular el rendimiento de un registro"""
    def calcular(self, registro) -> str:
        """Devuleve un resumen generico"""
        return f"Registro de {registro.id_activity.name}"

class CalculadoraCardio(CalculadoraRendimiento):
    """Calcula velocidad media a partir de distancia y tiempo"""
    def calcular(self, registro) -> str:
        try:
            distancia = float(registro.meta.get("distancia", 0) or 0)
            tiempo = float(registro.meta.get("tiempo", 0) or 0)
            if tiempo > 0:
                velocidad = distancia / (tiempo / 60)
                return f" Velocidad media: {velocidad:.1f} km/h ({distancia} km en {tiempo} min)"
            return "Cardio: sin tiempo registrado"
        except (ValueError, TypeError):
            return "Cardio: datos invalidos"

class CalculadoraFuerza(CalculadoraRendimiento):
    """Calcula el volumen total (peso x repeticiones)"""
    def calcular(self, registro) -> str:
        try:
            peso = float(registro.meta.get("peso", 0) or 0)
            reps = float(registro.meta.get("repeticiones", 0) or 0)
            volumen = peso * reps
            return f"Volumen total: {volumen:.1f} kg ({peso} kg x {reps} reps)"
        except (ValueError, TypeError):
            return "Fuerza: datos no validos"