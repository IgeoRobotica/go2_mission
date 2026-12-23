#!/usr/bin/env python3
import rclpy
import yaml
from math import atan2
from pathlib import Path
from rclpy.node import Node  
from tf2_ros import TransformListener, TransformException, Buffer
from go2_interfaces.srv import SaveWaypoint





class WaypointRecorder(Node):
    def __init__(self):
        super().__init__("waypoint_recorder")

        self.get_logger().info("Nodo waypoint_recorder iniciado")
        #path portable, si no existe la carpeta, se crea
        raw_path = self.declare_parameter(
            "output_file", "~/go2_missions/waypoints.yaml"
        ).get_parameter_value().string_value
        self.output_file = Path(raw_path).expanduser()
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.map_frame=self.declare_parameter("map_frame", "map").get_parameter_value().string_value
        self.base_frame=self.declare_parameter("base_frame", "base_link").get_parameter_value().string_value
        #para escuchar el tf tranform
        self.tf_buffer=Buffer()
        self.tf_listener=TransformListener(self.tf_buffer, self)
        #evita borrar los waypoints guardados si el archivo ya existe, sino crea uno nuevo
        if self.output_file.exists():
            with open(self.output_file, "r") as f:
                data=yaml.safe_load(f)
                if data and "waypoints" in data:
                    self.waypoints=data["waypoints"]
                else:
                    self.waypoints=[]
        else:
            self.waypoints=[]

        self.create_service(
            SaveWaypoint,
            "/save_waypoint",
            self.save_callback
        )
    #solo saca yaw no lo demás y funciona con una lista de 4 elementos [x,y,z,w]
    def yaw_from_quaternion(self, q):
        return atan2(2.0 * (q[3] * q[2] + q[0] * q[1]), 1.0 - 2.0 * (q[1] * q[1] + q[2] * q[2]))

    def save_callback(self,request,response):
        try:
            transform=self.tf_buffer.lookup_transform(self.map_frame, self.base_frame, rclpy.time.Time())
            x=round(float(transform.transform.translation.x),3)
            y=round(float(transform.transform.translation.y),3)
            quaternion = [
                transform.transform.rotation.x,
                transform.transform.rotation.y,
                transform.transform.rotation.z,
                transform.transform.rotation.w
            ]
            yaw=round(float(self.yaw_from_quaternion(quaternion)),3)
            #si no hay alias, se genera uno automático, sino se usa el que viene en el request
            alias=""
            if request.alias=="":
                alias=f"waypoint_{len(self.waypoints)+1}"
            else:
                alias=request.alias
            #si el alias ya existe, se devuelve un mensaje de error, evita duplicados
            if any(wp["alias"] == alias for wp in self.waypoints):
                response.success=False
                response.message=f"Alias '{alias}' ya existe. Por favor, elija otro alias."
                self.get_logger().warn(response.message)
                return response

            #construye el diccionario del waypoint y lo guarda en la lista, luego lo guarda en el archivo yaml
            self.waypoints.append({"alias":alias, "x":x, "y":y, "yaw":yaw})
            with open(self.output_file, "w") as f:
                yaml.safe_dump({"waypoints": self.waypoints}, sort_keys=False, stream=f)
            response.success=True
            response.message=f"Waypoint '{alias}' guardado en {self.output_file}"

        except TransformException as e:  
            response.success=False
            response.message=f"Error al obtener la transformada: {str(e)}"
        #ver el estado en log y returnar el response
        self.get_logger().info(response.message)
        return response

def main(args=None):
    rclpy.init(args=args)
    node = WaypointRecorder()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        print("Nodo detenido por el usuario")
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()