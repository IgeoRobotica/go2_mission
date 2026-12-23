# go2_mission

Paquete ROS 2 para gestión de misiones y grabación de waypoints del robot Unitree Go2.

## Dependencias

- ROS 2 (`rclpy`, `tf2_ros`, `geometry_msgs`, `nav2_simple_commander`)
- `go2_interfaces` (servicio `SaveWaypoint`)
- `PyYAML`

## Compilación

Desde la raíz del workspace:

```bash
colcon build --packages-select go2_mission
source install/setup.bash
```

## Nodos

### `waypoint_recorder`

Escucha la transformada TF entre `map_frame` y `base_frame` y guarda la pose actual (`x`, `y`, `yaw`) en un archivo YAML al llamar al servicio `/save_waypoint`.

**Ejecución:**

```bash
ros2 run go2_mission waypoint_recorder
```

Con parámetros personalizados:

```bash
ros2 run go2_mission waypoint_recorder --ros-args \
  -p output_file:=~/go2_missions/waypoints.yaml \
  -p map_frame:=map \
  -p base_frame:=base_link
```

**Parámetros:**

| Parámetro | Default | Descripción |
| :--- | :--- | :--- |
| `output_file` | `~/go2_missions/waypoints.yaml` | Ruta del archivo YAML donde se guardan los waypoints. |
| `map_frame` | `map` | Frame de referencia del mapa. |
| `base_frame` | `base_link` | Frame base del robot. |

**Servicio:**

- `/save_waypoint` (`go2_interfaces/srv/SaveWaypoint`): guarda la posición actual del robot. Si `alias` va vacío, asigna `waypoint_N` automáticamente. No permite aliases duplicados ni sobreescribe waypoints previos.

```bash
ros2 service call /save_waypoint go2_interfaces/srv/SaveWaypoint "{alias: 'entrada'}"
```

**Formato de salida (`waypoints.yaml`):**

```yaml
waypoints:
- alias: entrada
  x: 1.25
  y: -0.43
  yaw: 0.785
```
