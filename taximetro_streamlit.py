import streamlit as st
from core import Taximetro

st.set_page_config(page_title="Taxímetro F5", page_icon="🚕")
st.title("🚕 Taxímetro en Python - F5")

# Inicializar o recuperar el taxímetro desde session_state
if "taximetro" not in st.session_state:
    st.session_state.taximetro = Taximetro()

taxi = st.session_state.taximetro


# Tarifas por defecto
DEFAULT_STOP_RATE = 0.02
DEFAULT_MOVE_RATE = 0.05

# Configuración tarifas (solo si no hay viaje activo, incluyendo opción manual)
if not taxi.trip_active:
    st.subheader("⚙️ Configuración de tarifas")
    st.markdown(f"""
<div style='font-size:1.05em; color:#fff; margin-bottom:10px;'>
  <b>Tarifas por defecto:</b><br>
  🚗 VEHÍCULO EN MOVIMIENTO: <b>${DEFAULT_MOVE_RATE:.2f}/s</b><br>
  🛑 VEHÍCULO DETENIDO: <b>${DEFAULT_STOP_RATE:.2f}/s</b>
</div>
    """, unsafe_allow_html=True)
    use_custom_prices = st.radio(
        "¿Deseas configurar los precios manualmente?",
        ["No (usar valores predeterminados)", "Sí (ingresar manualmente)"]
    )
    if use_custom_prices == "Sí (ingresar manualmente)":
        stop_rate = st.number_input(
            "💵 Precio por segundo detenido:",
            min_value=0.0,
            value=taxi.stop_rate,
            step=0.01,
            key="custom_stop_rate"
        )
        move_rate = st.number_input(
            "💰 Precio por segundo en movimiento:",
            min_value=0.0,
            value=taxi.move_rate,
            step=0.01,
            key="custom_move_rate"
        )
        taxi.stop_rate = stop_rate
        taxi.move_rate = move_rate
    else:
        if taxi.stop_rate != DEFAULT_STOP_RATE:
            taxi.stop_rate = DEFAULT_STOP_RATE
        if taxi.move_rate != DEFAULT_MOVE_RATE:
            taxi.move_rate = DEFAULT_MOVE_RATE
            
    # Botón de inicio en la vista principal
    if not taxi.trip_active:
        if st.button("▶️ Iniciar viaje"):
            taxi.start_trip()
            st.rerun()

# Botones de control (solo visibles durante el viaje activo)
if taxi.trip_active:
    # Contenedor para botones de control
    control_container = st.container()
    with control_container:
        col1, col2, col3 = st.columns([1, 1, 1])
        
        # Botones de control en la misma línea
        if col1.button("🛑 Detener"):
            taxi.change_state("stop")
            st.info("🛑 Vehículo detenido")

        if col2.button("🚗 Mover"):
            taxi.change_state("moving")
            st.info("🚗 Vehículo en movimiento")
            
        if col3.button("❌ Finalizar viaje"):
            resumen = taxi.stop_trip()
            with st.container():
                st.subheader("🧾 Resumen del viaje:")
                st.write(f"⏱ Tiempo detenido: {resumen['stop_time']:.1f} segundos")
                st.write(f"🚙 Tiempo en movimiento: {resumen['moving_time']:.1f} segundos")
                st.write(f"💰 Total a pagar: **${resumen['fare']:.2f}**")
                if st.button("🔄 Salir al menú principal"):
                    st.session_state.taximetro = Taximetro()
                    st.rerun()

# Contenedor exclusivo para resumen
if "resumen_container" not in st.session_state:
    st.session_state.resumen_container = st.empty()

# Mostrar estado actual 
import time as _time
if taxi.trip_active:
    # Limpiar el resumen si se inicia un nuevo viaje
    st.session_state.resumen_container.empty()
    st.markdown(f"🟡 Estado actual: **{taxi.state.upper()}**")
    # Mostrar tarifa seleccionada en barra bonita
    tarifa_tipo = "Predeterminada" if (taxi.stop_rate == DEFAULT_STOP_RATE and taxi.move_rate == DEFAULT_MOVE_RATE) else "Personalizada"
    st.markdown(f"""
<div style='background-color:#e1f5fe;padding:0.5em 1em;border-radius:6px;margin-bottom:10px;color:#111;'>
<b>💲 Tarifa activa ({tarifa_tipo}):</b><br>
<span style='color:#1976d2;'>🚗 Movimiento:</span> <b>${taxi.move_rate:.2f}/s</b> &nbsp; | &nbsp; <span style='color:#c62828;'>🛑 Detenido:</span> <b>${taxi.stop_rate:.2f}/s</b>
</div>
    """, unsafe_allow_html=True)
    container = st.empty()
    while taxi.trip_active:
        with container.container():
            # Calcular tiempos con precisión
            elapsed_state = taxi.elapsed_in_state()
            stop_time = taxi.stop_time
            moving_time = taxi.moving_time
            
            # Actualizar tiempo según estado actual
            if taxi.state == "stop":
                stop_time += elapsed_state
            elif taxi.state == "moving":
                moving_time += elapsed_state
                
            # Calcular totales con alta precisión
            total_time = stop_time + moving_time
            fare = (stop_time * taxi.stop_rate) + (moving_time * taxi.move_rate)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("⏱️ Tiempo total", f"{total_time:.1f} s")
            c2.metric("🛑 Tiempo detenido", f"{stop_time:.1f} s")
            c3.metric("🚗 Tiempo en movimiento", f"{moving_time:.1f} s")
            c4.metric("💰 Dinero acumulado", f"${fare:.2f}")
        _time.sleep(0.1)
    # Limpiar el contenedor al salir del bucle para ocultar el contador
    container.empty()
