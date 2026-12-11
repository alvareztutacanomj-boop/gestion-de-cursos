# main.py
# Capa 3: Controlador Principal del Sistema de Registro de Cursos
from servicios import db, pedir_texto, pedir_entero, seleccionar_de_lista
from modelos import Programa, Ciclo, Docente, Curso, AsignacionCurso


def registrar_curso():
    print("\n--- REGISTRO DE CURSO ---")
    codigo = pedir_texto("Código del curso (Ej. CUR101): ")
    nombrecurso = pedir_texto("Nombre del curso: ")
    creditos = pedir_entero("Créditos: ", minimo=1)
    ht = pedir_entero("Horas Teóricas (HT): ", minimo=0)
    hp = pedir_entero("Horas Prácticas (HP): ", minimo=0)
    ciclo = pedir_texto("Ciclo (Ej. IV o 4to Ciclo): ")
    programa = pedir_texto("Programa (Ej. Ingeniería de Sistemas): ")

    ciclos_db = db.table("ciclos").select("*").execute().data
    id_ciclo = None
    if ciclos_db and pedir_texto("¿Vincular con un ciclo registrado en BD? (s/n): ").lower() == "s":
        elegido_c = seleccionar_de_lista(
            "CICLOS REGISTRADOS",
            ciclos_db,
            lambda c: f"[{c['codigo_ciclo']}] {c['descripcion']}"
        )
        if elegido_c:
            id_ciclo = elegido_c["id_ciclo"]
            ciclo = elegido_c["codigo_ciclo"]

    programas_db = db.table("programas").select("*").execute().data
    id_programa = None
    if programas_db and pedir_texto("¿Vincular con un programa registrado en BD? (s/n): ").lower() == "s":
        elegido_p = seleccionar_de_lista(
            "PROGRAMAS REGISTRADOS",
            programas_db,
            lambda p: f"{p['nombre_programa']} ({p['facultad']})"
        )
        if elegido_p:
            id_programa = elegido_p["id_programa"]
            programa = elegido_p["nombre_programa"]

    try:
        nuevo = Curso(codigo, nombrecurso, creditos, ht, hp, ciclo, programa, id_ciclo, id_programa)
        db.table("cursos").insert(nuevo.to_dict()).execute()
        print(f"✅ Curso '{nuevo.nombrecurso}' guardado en Supabase (Total horas: {nuevo.horas_totales}).")
    except Exception as e:
        print(f"❌ No se pudo guardar el curso (¿Código repetido?): {e}")


def registrar_programa():
    print("\n--- REGISTRO DE PROGRAMA ---")
    nombre_programa = pedir_texto("Nombre del programa: ")
    facultad = pedir_texto("Facultad / Área: ")

    try:
        nuevo = Programa(nombre_programa, facultad)
        db.table("programas").insert(nuevo.to_dict()).execute()
        print("✅ Programa registrado en Supabase.")
    except Exception as e:
        print(f"❌ No se pudo registrar el programa: {e}")


def registrar_ciclo():
    print("\n--- REGISTRO DE CICLO ---")
    codigo_ciclo = pedir_texto("Código del ciclo (Ej. I, II, IV): ")
    descripcion = pedir_texto("Descripción del ciclo (Ej. Cuarto Ciclo): ")

    try:
        nuevo = Ciclo(codigo_ciclo, descripcion)
        db.table("ciclos").insert(nuevo.to_dict()).execute()
        print("✅ Ciclo registrado en Supabase.")
    except Exception as e:
        print(f"❌ No se pudo registrar el ciclo: {e}")


def registrar_docente():
    print("\n--- REGISTRO DE DOCENTE ---")
    nombres = pedir_texto("Nombres: ")
    apellidos = pedir_texto("Apellidos: ")
    correo = pedir_texto("Correo electrónico: ")

    try:
        nuevo = Docente(nombres, apellidos, correo)
        db.table("docentes").insert(nuevo.to_dict()).execute()
        print("✅ Docente registrado en Supabase.")
    except Exception as e:
        print(f"❌ No se pudo registrar el docente: {e}")


def ver_cursos():
    print("\n--- CURSOS REGISTRADOS ---")
    cursos = db.table("cursos").select("*").order("codigo").execute().data
    if not cursos:
        print("⚠️ No hay cursos registrados.")
        return

    for c in cursos:
        total = int(c["ht"]) + int(c["hp"])
        print(
            f"[{c['codigo']}] {c['nombrecurso']} | Créditos: {c['creditos']} | "
            f"HT: {c['ht']} | HP: {c['hp']} (Total: {total}h) | "
            f"Ciclo: {c['ciclo']} | Programa: {c['programa']}"
        )


def modificar_curso():
    print("\n--- MODIFICAR CURSO ---")
    cursos = db.table("cursos").select("*").order("codigo").execute().data

    curso = seleccionar_de_lista(
        "SELECCIONA EL CURSO A MODIFICAR",
        cursos,
        lambda c: f"[{c['codigo']}] {c['nombrecurso']} | Cred: {c['creditos']} | HT:{c['ht']} HP:{c['hp']} | {c['ciclo']} | {c['programa']}"
    )

    if not curso:
        return

    print("\nDeja en blanco y presiona Enter para conservar el valor actual:")
    nuevo_nombre = input(f"Nombrecurso [{curso['nombrecurso']}]: ").strip() or curso["nombrecurso"]
    nuevo_ciclo = input(f"Ciclo [{curso['ciclo']}]: ").strip() or curso["ciclo"]
    nuevo_programa = input(f"Programa [{curso['programa']}]: ").strip() or curso["programa"]

    txt_cred = input(f"Créditos [{curso['creditos']}]: ").strip()
    nuevos_cred = int(txt_cred) if txt_cred else int(curso["creditos"])

    txt_ht = input(f"HT [{curso['ht']}]: ").strip()
    nuevo_ht = int(txt_ht) if txt_ht else int(curso["ht"])

    txt_hp = input(f"HP [{curso['hp']}]: ").strip()
    nuevo_hp = int(txt_hp) if txt_hp else int(curso["hp"])

    try:
        validado = Curso(
            curso["codigo"],
            nuevo_nombre,
            nuevos_cred,
            nuevo_ht,
            nuevo_hp,
            nuevo_ciclo,
            nuevo_programa,
            curso.get("id_ciclo"),
            curso.get("id_programa"),
        )
        db.table("cursos").update(validado.to_dict()).eq("codigo", curso["codigo"]).execute()
        print(f"✅ ¡Listo! Curso [{curso['codigo']}] actualizado en Supabase.")
    except Exception as e:
        print(f"❌ Error al actualizar el curso: {e}")


def eliminar_curso():
    print("\n--- ELIMINAR CURSO ---")
    cursos = db.table("cursos").select("*").order("codigo").execute().data

    curso = seleccionar_de_lista(
        "SELECCIONA EL CURSO A ELIMINAR",
        cursos,
        lambda c: f"[{c['codigo']}] {c['nombrecurso']} ({c['ciclo']} - {c['programa']})"
    )

    if not curso:
        return

    confirmar = pedir_texto(f"¿Seguro que deseas eliminar '{curso['codigo']} - {curso['nombrecurso']}'? (s/n): ").lower()
    if confirmar != "s":
        print("⚠️ Eliminación cancelada.")
        return

    try:
        db.table("cursos").delete().eq("codigo", curso["codigo"]).execute()
        print(f"✅ Curso [{curso['codigo']}] eliminado de Supabase.")
    except Exception as e:
        print(f"❌ Error al eliminar el curso: {e}")


def asignar_curso_docente():
    print("\n========== ASIGNAR CURSO A DOCENTE / AULA ==========")
    cursos = db.table("cursos").select("*").order("codigo").execute().data
    docentes = db.table("docentes").select("*").execute().data

    if not cursos:
        print("⚠️ Primero debes registrar al menos un curso.")
        return

    curso = seleccionar_de_lista(
        "SELECCIONA UN CURSO",
        cursos,
        lambda c: f"[{c['codigo']}] {c['nombrecurso']} ({c['ciclo']})"
    )
    if not curso:
        return

    id_docente = None
    nombre_docente = "Por asignar"
    if docentes:
        elegido_d = seleccionar_de_lista(
            "SELECCIONA UN DOCENTE",
            docentes,
            lambda d: f"{d['nombres']} {d['apellidos']} ({d.get('correo') or 'Sin correo'})"
        )
        if elegido_d:
            id_docente = elegido_d["id_docente"]
            nombre_docente = f"{elegido_d['nombres']} {elegido_d['apellidos']}"

    seccion = pedir_texto("Sección (Ej. A, B): ")
    aula = pedir_texto("Aula o Laboratorio (Ej. LAB-02, A-201): ")

    try:
        asignacion = AsignacionCurso(curso["codigo"], seccion, aula, id_docente)
        db.table("asignacion_cursos").insert(asignacion.to_dict()).execute()

        print("\n" + "=" * 46)
        print(f"📌 ASIGNACIÓN REGISTRADA: [{curso['codigo']}] {curso['nombrecurso']}")
        print(f"Docente : {nombre_docente}")
        print(f"Sección : {asignacion.seccion}")
        print(f"Aula    : {asignacion.aula}")
        print("=" * 46)
    except Exception as e:
        print(f"❌ Error al guardar la asignación: {e}")


def ver_asignaciones():
    print("\n========== CONSULTA DE ASIGNACIONES ==========")
    asignaciones = db.table("asignacion_cursos").select("*").execute().data
    if not asignaciones:
        print("⚠️ No hay asignaciones registradas.")
        return

    cursos = db.table("cursos").select("codigo, nombrecurso, ciclo, programa").execute().data
    docentes = db.table("docentes").select("id_docente, nombres, apellidos").execute().data

    mapa_cursos = {c["codigo"]: c for c in cursos}
    mapa_docentes = {d["id_docente"]: f"{d['nombres']} {d['apellidos']}" for d in docentes}

    print("\n" + "-" * 70)
    for a in asignaciones:
        info_curso = mapa_cursos.get(a["codigo_curso"], {})
        nombre_c = info_curso.get("nombrecurso", a["codigo_curso"])
        ciclo_c = info_curso.get("ciclo", "-")
        prog_c = info_curso.get("programa", "-")
        nombre_d = mapa_docentes.get(a.get("id_docente"), "Sin docente")
        print(
            f"ID #{a['id_asignacion']} | [{a['codigo_curso']}] {nombre_c} | "
            f"Ciclo: {ciclo_c} | Prog: {prog_c} | Sec: {a['seccion']} | "
            f"Aula: {a['aula']} | Docente: {nombre_d}"
        )
    print("-" * 70)


def mostrar_menu():
    print("\n" + "=" * 48)
    print("🎓 SISTEMA DE REGISTRO DE CURSOS - 3 CAPAS")
    print("=" * 48)
    print("1. 📚 Registrar Curso")
    print("2. 🏛️  Registrar Programa")
    print("3. 📅 Registrar Ciclo")
    print("4. 👨‍🏫 Registrar Docente")
    print("5. 📋 Ver Cursos")
    print("6. ✏️  Modificar Curso")
    print("7. 🗑️  Eliminar Curso")
    print("8. 📌 Asignar Curso (Sección / Aula / Docente)")
    print("9. 📄 Ver Asignaciones de Cursos")
    print("10. ❌ Salir")
    print("=" * 48)


if __name__ == "__main__":
    while True:
        mostrar_menu()
        opcion = pedir_texto("Seleccione una opción: ")

        if opcion == "1":
            registrar_curso()
        elif opcion == "2":
            registrar_programa()
        elif opcion == "3":
            registrar_ciclo()
        elif opcion == "4":
            registrar_docente()
        elif opcion == "5":
            ver_cursos()
        elif opcion == "6":
            modificar_curso()
        elif opcion == "7":
            eliminar_curso()
        elif opcion == "8":
            asignar_curso_docente()
        elif opcion == "9":
            ver_asignaciones()
        elif opcion == "10":
            print("Cerrando el sistema... ¡Hasta pronto! 👋")
            break
        else:
            print("⚠️ Opción no válida. Elige un número del 1 al 10.")