# modelos.py

class Programa:
    def __init__(self, nombre_programa, facultad):
        self.nombre_programa = nombre_programa.strip()
        self.facultad = facultad.strip()

    def to_dict(self):
        return {
            "nombre_programa": self.nombre_programa,
            "facultad": self.facultad,
        }


class Ciclo:
    def __init__(self, codigo_ciclo, descripcion):
        self.codigo_ciclo = codigo_ciclo.strip().upper()
        self.descripcion = descripcion.strip()

    def to_dict(self):
        return {
            "codigo_ciclo": self.codigo_ciclo,
            "descripcion": self.descripcion,
        }


class Docente:
    def __init__(self, nombres, apellidos, correo=None):
        self.nombres = nombres.strip()
        self.apellidos = apellidos.strip()
        self.correo = correo.strip() if correo else None

    def to_dict(self):
        return {
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "correo": self.correo,
        }


class Curso:
    def __init__(self, codigo, nombrecurso, creditos, ht, hp, ciclo, programa, id_ciclo=None, id_programa=None):
        self.codigo = codigo.strip().upper()
        self.nombrecurso = nombrecurso.strip()
        self.creditos = int(creditos)
        self.ht = int(ht)
        self.hp = int(hp)
        self.ciclo = ciclo.strip()
        self.programa = programa.strip()
        self.id_ciclo = id_ciclo
        self.id_programa = id_programa

    @property
    def horas_totales(self):
        return self.ht + self.hp

    def to_dict(self):
        return {
            "codigo": self.codigo,
            "nombrecurso": self.nombrecurso,
            "creditos": self.creditos,
            "ht": self.ht,
            "hp": self.hp,
            "ciclo": self.ciclo,
            "programa": self.programa,
            "id_ciclo": self.id_ciclo,
            "id_programa": self.id_programa,
        }


class AsignacionCurso:
    def __init__(self, codigo_curso, seccion, aula, id_docente=None):
        self.codigo_curso = codigo_curso.strip().upper()
        self.id_docente = id_docente
        self.seccion = seccion.strip().upper()
        self.aula = aula.strip().upper()

    def to_dict(self):
        return {
            "codigo_curso": self.codigo_curso,
            "id_docente": self.id_docente,
            "seccion": self.seccion,
            "aula": self.aula,
        }