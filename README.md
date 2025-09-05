<!-- Banner personalizado -->
<p align="center">
  <img src="https://github.com/MariaC1987/Inventario-de-Equipos/blob/master/Banner.png?raw=true" alt="Proyecto de Inventario" />
</p>

<!-- Título con typing effect  -->
<!-- Título con typing effect, (loop) estilo retro consola -->
<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=VT323&size=32&pause=800&color=9B3B68&center=true&vCenter=true&width=1000&lines=%E2%98%86%F0%9F%A6%9D+MariaC1987,+aprendiz+de+programaci%C3%B3n!%E2%9C%A8:*.%C2%B0%E2%98%85*+%E3%80%82;%E2%98%86+%F0%9F%96%A8Sistema+para+gestionar+equipos!%F0%9F%92%BB:*.%C2%B0%E2%98%85*" alt="Typing SVG" />
</p>






---

## 📦 Resumen del Proyecto  
Este es un **sistema de gestión de inventario de equipos para el club**, que guarda información básica y **detalles específicos según el tipo de equipo**, además de su **estado, ubicación y responsables asignados**.  

> 🦝 *“Yo me encargo quede bonito y organizado!: ¡así nunca se nos pierde un equipo!”*  

---

## 🗄️ Estructura de la Base de Datos  

- **Tabla principal `Equipos`**  
  Guarda los datos esenciales: número de serie 🔑, tipo, modelo, marca, estado, ubicación, estado de registro y bajas.  

- **Tablas especializadas**  
  Cada tipo de equipo tiene su propia tabla con atributos técnicos:  
  - 💻 **PC**  
  - 📻 **Radios**  
  - 🖨️ **Impresoras**  
  - 🖥️ **Monitores**  
  - 🔋 **UPS**  
  - 📺 **Decodificadores**  
  - 📷 **Cámaras**  
  - 🌐 **Switches**  
  - ☎️ **Teléfonos**  
  - 📱 **Tablets**  
  - 🔧 **Otros equipos**  

- **Tabla `Ubicaciones`**  
  Administra de manera jerárquica dónde están los equipos.  

---

## ⚙️ Lógica y Usos Clave  

- Registro rápido en estado **BORRADOR** ✏️.  
- Completar info y pasar a **COMPLETO** ✅.  
- Registro completo en un solo paso 🚀.  
- Funciones para: mover equipos, registrar bajas, listar activos, buscar con filtros.  
- Integridad referencial garantizada (nada de duplicar números de serie).  

> 🦝 *“Yo vigilo que todo esté ordenado y sin duplicados, ¿ok?”*  

---

## 🚀 Backend: Lo que espero  

- **APIs / servicios** para registrar, actualizar, buscar, reportar e imprimir 🖨️.  
- Validaciones y estados bien gestionados.  
- Administración de ubicaciones y responsables.  
- Manejo del ciclo de vida de equipos (altas, bajas y reemplazos).  

---

<!-- Footer con banner personalizado -->
<p align="center">
  <img src="https://github.com/MariaC1987/Inventario-de-Equipos/blob/master/Banner1.png?raw=true" alt="Gracias por visitar" />
</p>
