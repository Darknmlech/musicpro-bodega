import { useEffect, useState } from "react";

const API_V0_URL = "http://127.0.0.1:8000/api/v0";

const ESTADO_INICIAL_FORM = {
  sku: "",
  nombre: "",
  precio: "",
  stock_actual: 0,
  stock_minimo: 5,
  categoria: "",
};

const ESTILOS = {
  pagina: {
    minHeight: "100vh",
    padding: "2rem 1rem",
  },
  contenedor: {
    maxWidth: "1024px",
    margin: "0 auto",
  },
  header: {
    background: "#111827",
    color: "#ffffff",
    padding: "1.25rem 1.5rem",
    borderRadius: "10px",
    marginBottom: "1.5rem",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    flexWrap: "wrap",
    gap: "0.75rem",
  },
  titulo: {
    margin: 0,
    fontSize: "1.35rem",
    lineHeight: 1.3,
  },
  subtitulo: {
    margin: "0.2rem 0 0 0",
    fontSize: "0.85rem",
    color: "#9ca3af",
  },
  cardLogin: {
    maxWidth: "400px",
    margin: "3rem auto",
    background: "#ffffff",
    padding: "2rem",
    borderRadius: "12px",
    boxShadow: "0 4px 16px rgba(0, 0, 0, 0.08)",
    border: "1px solid #e5e7eb",
  },
  card: {
    background: "#ffffff",
    padding: "1.5rem",
    borderRadius: "10px",
    boxShadow: "0 2px 10px rgba(0, 0, 0, 0.05)",
    border: "1px solid #e5e7eb",
    marginBottom: "1.5rem",
  },
  label: {
    display: "flex",
    flexDirection: "column",
    gap: "0.35rem",
    fontSize: "0.9rem",
    fontWeight: 600,
    color: "#374151",
  },
  input: {
    width: "100%",
    padding: "0.6rem 0.75rem",
    borderRadius: "6px",
    border: "1px solid #d1d5db",
    fontSize: "0.95rem",
    backgroundColor: "#ffffff",
    color: "#111827",
  },
  btnPrimario: {
    background: "#2563eb",
    color: "#ffffff",
    border: "none",
    padding: "0.65rem 1.1rem",
    borderRadius: "6px",
    fontWeight: 600,
    fontSize: "0.95rem",
    cursor: "pointer",
  },
  btnSecundario: {
    background: "#6b7280",
    color: "#ffffff",
    border: "none",
    padding: "0.55rem 0.95rem",
    borderRadius: "6px",
    fontWeight: 600,
    fontSize: "0.85rem",
    cursor: "pointer",
  },
  btnPeligro: {
    background: "#dc2626",
    color: "#ffffff",
    border: "none",
    padding: "0.45rem 0.75rem",
    borderRadius: "6px",
    fontWeight: 600,
    fontSize: "0.82rem",
    cursor: "pointer",
  },
  btnEditar: {
    background: "#059669",
    color: "#ffffff",
    border: "none",
    padding: "0.45rem 0.75rem",
    borderRadius: "6px",
    fontWeight: 600,
    fontSize: "0.82rem",
    cursor: "pointer",
  },
  alertaError: {
    background: "#fee2e2",
    color: "#991b1b",
    border: "1px solid #fca5a5",
    padding: "0.85rem 1rem",
    borderRadius: "8px",
    marginBottom: "1rem",
    fontSize: "0.92rem",
  },
  alertaOk: {
    background: "#d1fae5",
    color: "#065f46",
    border: "1px solid #6ee7b7",
    padding: "0.85rem 1rem",
    borderRadius: "8px",
    marginBottom: "1rem",
    fontSize: "0.92rem",
  },
  tabla: {
    width: "100%",
    borderCollapse: "collapse",
    fontSize: "0.92rem",
  },
  th: {
    textAlign: "left",
    padding: "0.75rem",
    backgroundColor: "#f9fafb",
    borderBottom: "2px solid #e5e7eb",
    color: "#374151",
  },
  td: {
    padding: "0.75rem",
    borderBottom: "1px solid #e5e7eb",
  },
};

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("jwt_access") || "");
  const [usuario, setUsuario] = useState(null);
  const [modoRegistro, setModoRegistro] = useState(false);
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [productos, setProductos] = useState([]);
  const [categorias, setCategorias] = useState([]);
  const [form, setForm] = useState(ESTADO_INICIAL_FORM);
  const [editandoSku, setEditandoSku] = useState(null);

  const [mensaje, setMensaje] = useState("");
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(false);

  function interpretarErrorHttp(status, data) {
    if (status === 401) {
      return "Sesión expirada, token inválido o credenciales incorrectas (401). Vuelve a iniciar sesión.";
    }
    if (status === 403) {
      return "Acceso denegado: no tienes permisos para realizar esta acción (403).";
    }
    if (status === 404) {
      return "El recurso o producto solicitado no existe en el servidor (404).";
    }
    if (status === 400) {
      if (data && typeof data === "object") {
        const detalles = Object.entries(data)
          .map(([campo, msgs]) => `${campo}: ${Array.isArray(msgs) ? msgs.join(", ") : msgs}`)
          .join(" | ");
        return `Datos inválidos (400): ${detalles}`;
      }
      return "Datos inválidos enviados al servidor (400). Revisa los campos.";
    }
    if (status >= 500) {
      return "Error interno del servidor Django (500). Intenta nuevamente más tarde.";
    }
    return "Ocurrió un error inesperado al comunicarse con la API.";
  }

  async function peticionApi(endpoint, opciones = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(opciones.headers || {}),
    };

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const res = await fetch(`${API_V0_URL}${endpoint}`, {
      ...opciones,
      headers,
    });

    let data = null;
    if (res.status !== 204) {
      try {
        data = await res.json();
      } catch {
        data = null;
      }
    }

    if (!res.ok) {
      if (res.status === 401 && endpoint !== "/auth/login/") {
        cerrarSesion("Tu sesión expiró o el token no es válido (401).");
      }
      throw new Error(interpretarErrorHttp(res.status, data));
    }

    return data;
  }

  function cerrarSesion(motivo = "") {
    localStorage.removeItem("jwt_access");
    localStorage.removeItem("jwt_refresh");
    setToken("");
    setUsuario(null);
    setProductos([]);
    setEditandoSku(null);
    setForm(ESTADO_INICIAL_FORM);
    setMensaje("");
    if (motivo) {
      setError(motivo);
    }
  }

  async function manejarAuth(e) {
    e.preventDefault();
    setError("");
    setMensaje("");
    setCargando(true);
    try {
      const endpoint = modoRegistro ? "/auth/register/" : "/auth/login/";
      const payload = modoRegistro
        ? { username, password, email }
        : { username, password };

      const data = await peticionApi(endpoint, {
        method: "POST",
        body: JSON.stringify(payload),
      });

      localStorage.setItem("jwt_access", data.access);
      if (data.refresh) {
        localStorage.setItem("jwt_refresh", data.refresh);
      }
      setToken(data.access);
      setPassword("");
      setEmail("");
      setMensaje(
        modoRegistro
          ? "Cuenta creada e inicio de sesión exitoso."
          : "Inicio de sesión con JWT exitoso."
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  }

  async function cargarDatosIniciales() {
    setError("");
    setCargando(true);
    try {
      const [meData, prodData, catData] = await Promise.all([
        peticionApi("/auth/me/"),
        peticionApi("/productos/"),
        peticionApi("/catalogos/"),
      ]);
      setUsuario(meData);
      setProductos(Array.isArray(prodData) ? prodData : []);
      setCategorias(catData?.categorias || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  }

  useEffect(() => {
    if (token) {
      cargarDatosIniciales();
    }
  }, [token]);

  function manejarCambioForm(e) {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  function prepararEdicion(prod) {
    setError("");
    setMensaje("");
    setEditandoSku(prod.sku);
    setForm({
      sku: prod.sku,
      nombre: prod.nombre,
      precio: prod.precio,
      stock_actual: prod.stock_actual,
      stock_minimo: prod.stock_minimo,
      categoria: prod.categoria ?? "",
    });
  }

  function cancelarEdicion() {
    setEditandoSku(null);
    setForm(ESTADO_INICIAL_FORM);
  }

  async function manejarSubmitProducto(e) {
    e.preventDefault();
    setError("");
    setMensaje("");
    setCargando(true);

    const payload = {
      sku: form.sku.trim(),
      nombre: form.nombre.trim(),
      precio: Number(form.precio),
      stock_actual: Number(form.stock_actual),
      stock_minimo: Number(form.stock_minimo),
      categoria: form.categoria ? Number(form.categoria) : null,
    };

    try {
      if (editandoSku) {
        await peticionApi(`/productos/${encodeURIComponent(editandoSku)}/`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setMensaje(`Producto ${editandoSku} actualizado correctamente.`);
      } else {
        await peticionApi("/productos/", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setMensaje(`Producto ${payload.sku} creado correctamente.`);
      }

      cancelarEdicion();
      const prodActualizados = await peticionApi("/productos/");
      setProductos(Array.isArray(prodActualizados) ? prodActualizados : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  }

  async function manejarEliminarProducto(sku) {
    setError("");
    setMensaje("");
    setCargando(true);
    try {
      await peticionApi(`/productos/${encodeURIComponent(sku)}/`, {
        method: "DELETE",
      });
      setMensaje(`Producto ${sku} eliminado.`);
      if (editandoSku === sku) {
        cancelarEdicion();
      }
      setProductos((prev) => prev.filter((p) => p.sku !== sku));
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  }

  return (
    <div style={ESTILOS.pagina}>
      <div style={ESTILOS.contenedor}>
        <header style={ESTILOS.header}>
          <div>
            <h1 style={ESTILOS.titulo}>MusicPro Bodega</h1>
            <p style={ESTILOS.subtitulo}>Panel de Gestión — API Interna (/api/v0/)</p>
          </div>
          {token && (
            <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
              <span style={{ fontSize: "0.9rem" }}>
                Usuario: <strong>{usuario ? usuario.username : "..."}</strong>
              </span>
              <button
                onClick={() => cerrarSesion("Sesión cerrada.")}
                style={ESTILOS.btnSecundario}
              >
                Cerrar sesión
              </button>
            </div>
          )}
        </header>

        {error && <div style={ESTILOS.alertaError}>{error}</div>}
        {mensaje && <div style={ESTILOS.alertaOk}>{mensaje}</div>}

        {!token ? (
          <form onSubmit={manejarAuth} style={ESTILOS.cardLogin}>
            <h2 style={{ marginTop: 0, marginBottom: "1.25rem", textAlign: "center" }}>
              {modoRegistro ? "Crear Cuenta (JWT)" : "Iniciar Sesión (JWT)"}
            </h2>
            <div style={{ display: "grid", gap: "1rem" }}>
              <label style={ESTILOS.label}>
                Usuario
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Ingresa tu usuario"
                  required
                  style={ESTILOS.input}
                />
              </label>

              {modoRegistro && (
                <label style={ESTILOS.label}>
                  Correo (opcional)
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="usuario@correo.cl"
                    style={ESTILOS.input}
                  />
                </label>
              )}

              <label style={ESTILOS.label}>
                Contraseña
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  style={ESTILOS.input}
                />
              </label>

              <button
                type="submit"
                disabled={cargando}
                style={{ ...ESTILOS.btnPrimario, width: "100%", marginTop: "0.25rem" }}
              >
                {cargando
                  ? "Procesando..."
                  : modoRegistro
                  ? "Crear cuenta y entrar"
                  : "Ingresar"}
              </button>

              <button
                type="button"
                onClick={() => {
                  setError("");
                  setMensaje("");
                  setModoRegistro((prev) => !prev);
                }}
                style={{ ...ESTILOS.btnSecundario, width: "100%" }}
              >
                {modoRegistro
                  ? "¿Ya tienes cuenta? Iniciar sesión"
                  : "Crear cuenta nueva"}
              </button>
            </div>
          </form>
        ) : (
          <>
            <form onSubmit={manejarSubmitProducto} style={ESTILOS.card}>
              <h3 style={{ marginTop: 0, marginBottom: "1rem" }}>
                {editandoSku ? `Editando producto: ${editandoSku}` : "Registrar Nuevo Producto"}
              </h3>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                  gap: "1rem",
                }}
              >
                <label style={ESTILOS.label}>
                  SKU
                  <input
                    type="text"
                    name="sku"
                    value={form.sku}
                    onChange={manejarCambioForm}
                    disabled={Boolean(editandoSku)}
                    required
                    style={ESTILOS.input}
                  />
                </label>

                <label style={ESTILOS.label}>
                  Nombre
                  <input
                    type="text"
                    name="nombre"
                    value={form.nombre}
                    onChange={manejarCambioForm}
                    required
                    style={ESTILOS.input}
                  />
                </label>

                <label style={ESTILOS.label}>
                  Categoría
                  <select
                    name="categoria"
                    value={form.categoria}
                    onChange={manejarCambioForm}
                    required
                    style={ESTILOS.input}
                  >
                    <option value="">-- Selecciona --</option>
                    {categorias.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.nombre}
                      </option>
                    ))}
                  </select>
                </label>

                <label style={ESTILOS.label}>
                  Precio
                  <input
                    type="number"
                    step="0.01"
                    name="precio"
                    value={form.precio}
                    onChange={manejarCambioForm}
                    required
                    style={ESTILOS.input}
                  />
                </label>

                <label style={ESTILOS.label}>
                  Stock actual
                  <input
                    type="number"
                    name="stock_actual"
                    value={form.stock_actual}
                    onChange={manejarCambioForm}
                    required
                    style={ESTILOS.input}
                  />
                </label>

                <label style={ESTILOS.label}>
                  Stock mínimo
                  <input
                    type="number"
                    name="stock_minimo"
                    value={form.stock_minimo}
                    onChange={manejarCambioForm}
                    required
                    style={ESTILOS.input}
                  />
                </label>
              </div>

              <div style={{ display: "flex", gap: "0.75rem", marginTop: "1.25rem" }}>
                <button type="submit" disabled={cargando} style={ESTILOS.btnPrimario}>
                  {editandoSku ? "Guardar cambios" : "Crear producto"}
                </button>
                {editandoSku && (
                  <button type="button" onClick={cancelarEdicion} style={ESTILOS.btnSecundario}>
                    Cancelar
                  </button>
                )}
              </div>
            </form>

            <div style={ESTILOS.card}>
              <h3 style={{ marginTop: 0, marginBottom: "1rem" }}>
                Inventario de Productos ({productos.length})
              </h3>
              <div style={{ overflowX: "auto" }}>
                <table style={ESTILOS.tabla}>
                  <thead>
                    <tr>
                      <th style={ESTILOS.th}>SKU</th>
                      <th style={ESTILOS.th}>Nombre</th>
                      <th style={ESTILOS.th}>Categoría</th>
                      <th style={ESTILOS.th}>Stock</th>
                      <th style={ESTILOS.th}>Mín.</th>
                      <th style={ESTILOS.th}>Precio</th>
                      <th style={ESTILOS.th}>Acciones</th>
                    </tr>
                  </thead>
                  <tbody>
                    {productos.length === 0 ? (
                      <tr>
                        <td colSpan="7" style={{ ...ESTILOS.td, textAlign: "center", color: "#6b7280" }}>
                          No hay productos registrados.
                        </td>
                      </tr>
                    ) : (
                      productos.map((p) => (
                        <tr key={p.sku}>
                          <td style={ESTILOS.td}><strong>{p.sku}</strong></td>
                          <td style={ESTILOS.td}>{p.nombre}</td>
                          <td style={ESTILOS.td}>{p.categoria_nombre || p.categoria}</td>
                          <td style={ESTILOS.td}>{p.stock_actual}</td>
                          <td style={ESTILOS.td}>{p.stock_minimo}</td>
                          <td style={ESTILOS.td}>${Number(p.precio).toLocaleString("es-CL")}</td>
                          <td style={{ ...ESTILOS.td, display: "flex", gap: "0.5rem" }}>
                            <button onClick={() => prepararEdicion(p)} style={ESTILOS.btnEditar}>
                              Editar
                            </button>
                            <button onClick={() => manejarEliminarProducto(p.sku)} style={ESTILOS.btnPeligro}>
                              Eliminar
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}