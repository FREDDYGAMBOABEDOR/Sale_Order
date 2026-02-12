# Módulo: Gestión de Pedidos de Venta - Odoo 14

## IMPORTANTE: Configuración de Permisos

Después de instalar este módulo, **DEBES asignar permisos a los usuarios** para que puedan ver el menú.

#### - Desde el Grupo (Modo Desarrollador)
1. Activa el **Modo Desarrollador**: Configuración → Activar el modo de desarrollador
2. Ve a: **Configuración → Técnico → Seguridad → Grupos**
3. Busca: **"Administrador"** (categoría: Pedidos de Venta)
4. Abre el grupo
5. Pestaña: **Usuarios**
6. Haz clic en **Editar**
7. Haz clic en **Agregar una línea**
8. Selecciona el usuario
9. Haz clic en **Guardar**

## Estructura del Módulo

```
sale_order_custom/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── sale_order_custom.py
│   ├── sale_order_line.py
│   └── account_move_inherit.py
├── views/
│   ├── sale_order_custom_views.xml
│   └── account_move_inherit_views.xml
└── security/
    ├── security.xml
    └── ir.model.access.csv

