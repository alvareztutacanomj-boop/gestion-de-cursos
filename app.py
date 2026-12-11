# app.py
# Capa 3 (Vista Web): Sistema de Registro de Cursos con Streamlit
import streamlit as st
from servicios import db
from modelos import Programa, Ciclo, Docente, Curso, AsignacionCurso

# Configuración de la página
st.set_page_config(page_title="Sistema de Registro de Cursos", page_icon="🎓", layout="wide")

# ==========================================
# MENÚ LATERAL (NAVEGACIÓN)
# ==========================================
st.sidebar.title("🎓 Registro de Cursos")
opcion = st.sidebar.radio(
    "Menú Principal",
    [
        "📚 Cursos",
        "🏛️ Programas y Ciclos",
        "👨‍🏫 Docentes",
        "📌 Asignación de Cursos",
        "📊 Resumen Académico",
    ],
)

# ==========================================
# 1. CURSOS (Ver, Registrar, Modificar, Eliminar)
# ==========================================
if opcion == "📚 Cursos":
    st.header("📚 Gestión de Cursos")
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Ver Cursos",
        "➕ Registrar Curso",
        "✏️ Modificar Curso",
        "🗑️ Eliminar Curso",
    ])

    # --- TAB 1: VER CURSOS ---
    with tab1:
        cursos = db.table("cursos").select("*").order("codigo").execute().data
        if cursos:
            st.dataframe(cursos, use_container_width=True)
        else:
            st.info("No hay cursos registrados aún.")

    # --- TAB 2: REGISTRAR CURSO ---
    with tab2:
        ciclos_db = db.table("ciclos").select("*").execute().data
        programas_db = db.table("programas").select("*").execute().data

        with st.form("form_curso", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                codigo = st.text_input("Código del curso (Ej. CUR101)")
                nombrecurso = st.text_input("Nombre del curso")
                creditos = st.number_input("Créditos", min_value=1, max_value=10, step=1, value=3)
            with c2:
                ht = st.number_input("Horas Teóricas (HT)", min_value=0, max_value=20, step=1, value=2)
                hp = st.number_input("Horas Prácticas (HP)", min_value=0, max_value=20, step=1, value=2)

                # Si hay ciclos registrados en BD permite elegir o escribir manual
                if ciclos_db:
                    map_ciclos = {f"{c['codigo_ciclo']} - {c['descripcion']}": c for c in ciclos_db}
                    ciclo_sel = st.selectbox("Ciclo", list(map_ciclos.keys()))
                    ciclo = map_ciclos[ciclo_sel]["codigo_ciclo"]
                    id_ciclo = map_ciclos[ciclo_sel]["id_ciclo"]
                else:
                    ciclo = st.text_input("Ciclo (Ej. IV)")
                    id_ciclo = None

                # Si hay programas registrados en BD permite elegir o escribir manual
                if programas_db:
                    map_prog = {p["nombre_programa"]: p for p in programas_db}
                    prog_sel = st.selectbox("Programa", list(map_prog.keys()))
                    programa = prog_sel
                    id_programa = map_prog[prog_sel]["id_programa"]
                else:
                    programa = st.text_input("Programa (Ej. Ingeniería de Sistemas)")
                    id_programa = None

            if st.form_submit_button("Guardar Curso", type="primary"):
                if not codigo.strip() or not nombrecurso.strip() or not ciclo.strip() or not programa.strip():
                    st.warning("Completa todos los campos obligatorios.")
                else:
                    try:
                        nuevo = Curso(
                            codigo.strip(),
                            nombrecurso.strip(),
                            int(creditos),
                            int(ht),
                            int(hp),
                            ciclo.strip(),
                            programa.strip(),
                            id_ciclo,
                            id_programa,
                        )
                        db.table("cursos").insert(nuevo.to_dict()).execute()
                        st.success(f"✅ Curso '{nuevo.nombrecurso}' guardado (Total horas: {nuevo.horas_totales}).")
                    except Exception as e:
                        st.error(f"❌ Error al guardar (¿Código repetido?): {e}")

    # --- TAB 3: MODIFICAR CURSO ---
    with tab3:
        cursos = db.table("cursos").select("*").order("codigo").execute().data
        if not cursos:
            st.info("No hay cursos para modificar.")
        else:
            opciones_curso = {f"[{c['codigo']}] {c['nombrecurso']}": c for c in cursos}
            elegido = st.selectbox("Selecciona el curso a modificar", list(opciones_curso.keys()))
            c_sel = opciones_curso[elegido]

            col1, col2 = st.columns(2)
            with col1:
                nuevo_nombre = st.text_input("Nombre del curso", value=c_sel["nombrecurso"])
                nuevos_cred = st.number_input("Créditos", min_value=1, max_value=10, value=int(c_sel["creditos"]), step=1)
                nuevo_ciclo = st.text_input("Ciclo", value=c_sel["ciclo"])
            with col2:
                nuevo_ht = st.number_input("Horas Teóricas (HT)", min_value=0, max_value=20, value=int(c_sel["ht"]), step=1)
                nuevo_hp = st.number_input("Horas Prácticas (HP)", min_value=0, max_value=20, value=int(c_sel["hp"]), step=1)
                nuevo_prog = st.text_input("Programa", value=c_sel["programa"])

            if st.button("Actualizar Curso"):
                if nuevo_nombre.strip() and nuevo_ciclo.strip() and nuevo_prog.strip():
                    try:
                        actualizado = Curso(
                            c_sel["codigo"],
                            nuevo_nombre.strip(),
                            int(nuevos_cred),
                            int(nuevo_ht),
                            int(nuevo_hp),
                            nuevo_ciclo.strip(),
                            nuevo_prog.strip(),
                            c_sel.get("id_ciclo"),
                            c_sel.get("id_programa"),
                        )
                        db.table("cursos").update(actualizado.to_dict()).eq("codigo", c_sel["codigo"]).execute()
                        st.success(f"✅ Curso [{c_sel['codigo']}] actualizado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error al actualizar: {e}")

    # --- TAB 4: ELIMINAR CURSO ---
    with tab4:
        cursos = db.table("cursos").select("*").order("codigo").execute().data
        if not cursos:
            st.info("No hay cursos para eliminar.")
        else:
            opciones_del = {f"[{c['codigo']}] {c['nombrecurso']} ({c['ciclo']})": c for c in cursos}
            elegido_del = st.selectbox("Selecciona el curso a eliminar", list(opciones_del.keys()))
            c_del = opciones_del[elegido_del]

            if st.button("🗑️ Eliminar Curso", type="primary"):
                try:
                    db.table("cursos").delete().eq("codigo", c_del["codigo"]).execute()
                    st.success(f"✅ Curso [{c_del['codigo']}] eliminado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error al eliminar: {e}")

# ==========================================
# 2. PROGRAMAS Y CICLOS
# ==========================================
elif opcion == "🏛️ Programas y Ciclos":
    st.header("🏛️ Gestión de Programas y Ciclos")
    col_prog, col_ciclo = st.columns(2)

    with col_prog:
        st.subheader("➕ Registrar Programa")
        with st.form("form_programa", clear_on_submit=True):
            nom_prog = st.text_input("Nombre del programa")
            facultad = st.text_input("Facultad / Área")
            if st.form_submit_button("Guardar Programa"):
                if not nom_prog.strip() or not facultad.strip():
                    st.warning("Completa nombre y facultad.")
                else:
                    try:
                        nuevo = Programa(nom_prog.strip(), facultad.strip())
                        db.table("programas").insert(nuevo.to_dict()).execute()
                        st.success("✅ Programa registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

        st.subheader("📋 Lista de Programas")
        programas = db.table("programas").select("*").execute().data
        if programas:
            st.dataframe(programas, use_container_width=True)
        else:
            st.info("No hay programas registrados.")

    with col_ciclo:
        st.subheader("➕ Registrar Ciclo")
        with st.form("form_ciclo", clear_on_submit=True):
            cod_ciclo = st.text_input("Código del ciclo (Ej. IV)")
            desc_ciclo = st.text_input("Descripción (Ej. Cuarto Ciclo)")
            if st.form_submit_button("Guardar Ciclo"):
                if not cod_ciclo.strip() or not desc_ciclo.strip():
                    st.warning("Completa código y descripción.")
                else:
                    try:
                        nuevo = Ciclo(cod_ciclo.strip(), desc_ciclo.strip())
                        db.table("ciclos").insert(nuevo.to_dict()).execute()
                        st.success("✅ Ciclo registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

        st.subheader("📋 Lista de Ciclos")
        ciclos = db.table("ciclos").select("*").execute().data
        if ciclos:
            st.dataframe(ciclos, use_container_width=True)
        else:
            st.info("No hay ciclos registrados.")

# ==========================================
# 3. DOCENTES
# ==========================================
elif opcion == "👨‍🏫 Docentes":
    st.header("👨‍🏫 Gestión de Docentes")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("➕ Registrar Docente")
        with st.form("form_docente", clear_on_submit=True):
            nombres = st.text_input("Nombres")
            apellidos = st.text_input("Apellidos")
            correo = st.text_input("Correo electrónico")
            if st.form_submit_button("Guardar Docente"):
                if not nombres.strip() or not apellidos.strip():
                    st.warning("Completa nombres y apellidos.")
                else:
                    try:
                        nuevo = Docente(nombres.strip(), apellidos.strip(), correo.strip() or None)
                        db.table("docentes").insert(nuevo.to_dict()).execute()
                        st.success("✅ Docente registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿Correo repetido?): {e}")

    with col2:
        st.subheader("📋 Lista de Docentes")
        docentes = db.table("docentes").select("*").execute().data
        if docentes:
            st.dataframe(docentes, use_container_width=True)
        else:
            st.info("No hay docentes registrados.")

# ==========================================
# 4. ASIGNACIÓN DE CURSOS
# ==========================================
elif opcion == "📌 Asignación de Cursos":
    st.header("📌 Asignación de Cursos a Docentes y Aulas")

    cursos = db.table("cursos").select("*").order("codigo").execute().data
    docentes = db.table("docentes").select("*").execute().data

    if not cursos:
        st.warning("⚠️ Primero debes registrar al menos un curso.")
    else:
        with st.form("form_asignacion", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                map_cursos = {f"[{c['codigo']}] {c['nombrecurso']} ({c['ciclo']})": c for c in cursos}
                curso_sel = map_cursos[st.selectbox("Curso", list(map_cursos.keys()))]

                if docentes:
                    map_doc = {f"{d['nombres']} {d['apellidos']}": d for d in docentes}
                    doc_sel = map_doc[st.selectbox("Docente", list(map_doc.keys()))]
                    id_docente = doc_sel["id_docente"]
                else:
                    st.info("No hay docentes registrados (se guardará sin docente).")
                    id_docente = None

            with c2:
                seccion = st.text_input("Sección (Ej. A, B)")
                aula = st.text_input("Aula o Laboratorio (Ej. LAB-02)")

            if st.form_submit_button("Guardar Asignación", type="primary"):
                if not seccion.strip() or not aula.strip():
                    st.warning("Completa sección y aula.")
                else:
                    try:
                        nueva_asig = AsignacionCurso(curso_sel["codigo"], seccion.strip(), aula.strip(), id_docente)
                        db.table("asignacion_cursos").insert(nueva_asig.to_dict()).execute()
                        st.success("✅ Asignación registrada correctamente.")
                        st.balloons()
                    except Exception as e:
                        st.error(f"❌ Error al asignar: {e}")

    st.divider()
    st.subheader("📄 Asignaciones Registradas")
    asignaciones = db.table("asignacion_cursos").select("*").execute().data
    if asignaciones:
        mapa_c = {c["codigo"]: c for c in cursos}
        mapa_d = {d["id_docente"]: f"{d['nombres']} {d['apellidos']}" for d in docentes}

        tabla_asig = [
            {
                "ID": a["id_asignacion"],
                "Código": a["codigo_curso"],
                "Curso": mapa_c.get(a["codigo_curso"], {}).get("nombrecurso", a["codigo_curso"]),
                "Ciclo": mapa_c.get(a["codigo_curso"], {}).get("ciclo", "-"),
                "Programa": mapa_c.get(a["codigo_curso"], {}).get("programa", "-"),
                "Sección": a["seccion"],
                "Aula": a["aula"],
                "Docente": mapa_d.get(a.get("id_docente"), "Sin asignar"),
            }
            for a in asignaciones
        ]
        st.dataframe(tabla_asig, use_container_width=True)
    else:
        st.info("No hay asignaciones registradas aún.")

# ==========================================
# 5. RESUMEN ACADÉMICO
# ==========================================
elif opcion == "📊 Resumen Académico":
    st.header("📊 Resumen Académico del Sistema")
    cursos = db.table("cursos").select("*").execute().data
    docentes = db.table("docentes").select("*").execute().data
    asignaciones = db.table("asignacion_cursos").select("*").execute().data

    total_cursos = len(cursos)
    total_creditos = sum(int(c["creditos"]) for c in cursos)
    total_horas = sum(int(c["ht"]) + int(c["hp"]) for c in cursos)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Cursos", total_cursos)
    m2.metric("Total Créditos", total_creditos)
    m3.metric("Total Horas (HT + HP)", total_horas)
    m4.metric("Docentes Registrados", len(docentes))

    st.divider()
    if cursos:
        ciclos_disp = ["Todos"] + sorted(list({c["ciclo"] for c in cursos}))
        filtro_ciclo = st.selectbox("Filtrar cursos por Ciclo", ciclos_disp)

        filtrados = cursos if filtro_ciclo == "Todos" else [c for c in cursos if c["ciclo"] == filtro_ciclo]
        st.dataframe(filtrados, use_container_width=True)