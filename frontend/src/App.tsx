// App shell del frontend de SAO ENCA 2030 (tarea 21 — cableado de navegación).
//
// Conecta las cinco vistas por nivel (Ejes → Metas → Objetivos → Indicadores →
// Actividades) en un flujo de drill-down con REGRESO (Req 7.3, 7.6).
//
// DECISIÓN DE NAVEGACIÓN (TECHNICAL_DECISION, documentada aquí y en el README):
// se usa una navegación por ESTADO en memoria, SIN añadir `react-router-dom`.
// Justificación (coherente con tech.md §33 y §40, "evitar sobreingeniería"):
//   - El drill-down es estrictamente lineal: Eje → Meta → Objetivo → Indicador
//     → Actividad. No hay rutas transversales ni enlaces profundos requeridos.
//   - Cada nivel necesita la ENTIDAD PADRE (no solo su id) para mostrar su
//     contexto; esa entidad ya se tiene en memoria al seleccionarla en la lista
//     del nivel superior, por lo que una pila de niveles es suficiente y evita
//     volver a pedir el padre a la API.
//   - No añadir una dependencia de router mantiene el stack mínimo (React + TS)
//     mientras el alcance del MVP sea esta navegación lineal. Si en el futuro se
//     necesitan enlaces profundos o URLs compartibles, podrá incorporarse un
//     router (p. ej. react-router-dom con versión fijada) sin cambiar las vistas.
//
// La navegación es una PILA de niveles. El drill-down apila un nivel; las migas
// de pan permiten regresar recortando la pila al índice elegido (Req 7.6).

import { useState } from "react";

import { ResumenEnca } from "./components";
import {
  ActividadesPage,
  BibliometriaPage,
  BiodiversidadPage,
  EjesPage,
  IndicadoresPage,
  MetasPage,
  ObjetivosPage,
} from "./pages";
import { API_URL, STATIC_MODE } from "./config";
import type { Eje, Indicador, Meta, Objetivo } from "./types";

/**
 * Un nivel de la pila de navegación. Cada nivel (salvo la raíz de Ejes) lleva la
 * entidad padre seleccionada, necesaria para listar sus hijos y crear nuevos.
 */
type NavLevel =
  | { readonly kind: "ejes" }
  | { readonly kind: "metas"; readonly eje: Eje }
  | { readonly kind: "objetivos"; readonly meta: Meta }
  | { readonly kind: "indicadores"; readonly objetivo: Objetivo }
  | { readonly kind: "actividades"; readonly indicador: Indicador };

/** Pestañas de nivel superior: Seguimiento ENCA, Bibliometría y Biodiversidad. */
type Tab = "enca" | "bibliometria" | "biodiversidad";

export function App() {
  // Pestaña activa de nivel superior. Por defecto, Seguimiento ENCA.
  const [tab, setTab] = useState<Tab>("enca");
  // La pila siempre empieza en el nivel raíz (Ejes), la vista inicial (Req 7.1).
  const [stack, setStack] = useState<readonly NavLevel[]>([{ kind: "ejes" }]);

  const current = stack[stack.length - 1];

  /** Apila un nuevo nivel (drill-down al nivel inferior). */
  function push(level: NavLevel) {
    setStack((prev) => [...prev, level]);
  }

  /** Regresa recortando la pila al índice indicado por las migas (Req 7.6). */
  function navigateTo(index: number) {
    setStack((prev) => prev.slice(0, index + 1));
  }

  function renderCurrent(level: NavLevel) {
    switch (level.kind) {
      case "ejes":
        return <EjesPage onSelectEje={(eje) => push({ kind: "metas", eje })} />;
      case "metas":
        return (
          <MetasPage
            eje={level.eje}
            onSelectMeta={(meta) => push({ kind: "objetivos", meta })}
          />
        );
      case "objetivos":
        return (
          <ObjetivosPage
            meta={level.meta}
            onSelectObjetivo={(objetivo) => push({ kind: "indicadores", objetivo })}
          />
        );
      case "indicadores":
        return (
          <IndicadoresPage
            objetivo={level.objetivo}
            onSelectIndicador={(indicador) => push({ kind: "actividades", indicador })}
          />
        );
      case "actividades":
        return <ActividadesPage indicador={level.indicador} />;
    }
  }

  // En modo estático (demo), los datos salen del snapshot JSON incluido en el
  // sitio, así que no se requiere VITE_API_URL. En modo normal sí.
  const apiConfigured = STATIC_MODE || API_URL.trim().length > 0;

  /** Clase CSS de un botón de pestaña según si está activa. */
  function tabClass(active: boolean): string {
    return active ? "tab tab--activa" : "tab";
  }

  /** Clase del hero (foto de ave) según la pestaña activa. */
  const heroClass =
    tab === "enca"
      ? "hero hero--enca"
      : tab === "bibliometria"
        ? "hero hero--bibliometria"
        : "hero hero--biodiversidad";

  /** Título y subtítulo del hero por vista. */
  const heroTexto =
    tab === "enca"
      ? {
          titulo: "Seguimiento ENCA",
          sub: "Estructura de la Estrategia: Eje → Meta → Objetivo → Indicador → Actividad.",
        }
      : tab === "bibliometria"
        ? {
            titulo: "Bibliometría",
            sub: "Análisis de publicaciones científicas sobre aves de Colombia.",
          }
        : {
            titulo: "Biodiversidad",
            sub: "Registros de ocurrencia de aves de Colombia (datos de GBIF).",
          };

  return (
    <main className="app">
      {/* Barra de marca RNOA. */}
      <div className="marca">
        <strong>SAO · ENCA 2030</strong>
        <span className="marca__sub">Observatorio de aves</span>
      </div>

      {/* Navegación de nivel superior. */}
      <nav className="tabs" role="tablist" aria-label="Secciones">
        <button
          type="button"
          role="tab"
          aria-selected={tab === "enca"}
          onClick={() => setTab("enca")}
          className={tabClass(tab === "enca")}
        >
          Seguimiento ENCA
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "bibliometria"}
          onClick={() => setTab("bibliometria")}
          className={tabClass(tab === "bibliometria")}
        >
          Bibliometría
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "biodiversidad"}
          onClick={() => setTab("biodiversidad")}
          className={tabClass(tab === "biodiversidad")}
        >
          Biodiversidad
        </button>
      </nav>

      {/* Cabecera con foto de ave de la vista activa. */}
      <header className={heroClass}>
        <h1>{heroTexto.titulo}</h1>
        <p>{heroTexto.sub}</p>
      </header>

      {!apiConfigured ? (
        <p>
          <em>
            VITE_API_URL no configurada (defínela en <code>frontend/.env</code>). La
            interfaz no podrá consultar datos hasta configurarla.
          </em>
        </p>
      ) : null}

      {tab === "enca" ? (
        <>
          {/* Totales de la estructura (adorno informativo), solo en la vista
              raíz (Ejes) para no distraer durante el drill-down. */}
          {stack.length === 1 ? <ResumenEnca /> : null}
          {/* Botón "Volver": regresa un nivel. Solo aparece cuando no se está en
              la raíz (Ejes). Es más visible que usar las migas de pan. */}
          {stack.length > 1 ? (
            <button
              type="button"
              onClick={() => navigateTo(stack.length - 2)}
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "0.35rem",
                marginBottom: "0.75rem",
                padding: "0.4rem 0.9rem",
                border: "1px solid #2a6f4b",
                borderRadius: "0.375rem",
                backgroundColor: "#fff",
                color: "#2a6f4b",
                cursor: "pointer",
                fontSize: "0.9rem",
                fontWeight: 600,
              }}
            >
              ← Volver
            </button>
          ) : null}
          {renderCurrent(current)}
        </>
      ) : tab === "bibliometria" ? (
        <BibliometriaPage />
      ) : (
        <BiodiversidadPage />
      )}
    </main>
  );
}
