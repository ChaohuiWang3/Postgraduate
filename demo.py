import carla
import random
import time
import csv


#Initialize the connection
client = carla.Client('localhost', 2000)
client.set_timeout(10.0)

#Load Map
world = client.load_world('Town10HD')
blueprint_library = world.get_blueprint_library()
spawn_points = world.get_map().get_spawn_points()

#Get vehicles and spawn points
vehicle_blueprints = blueprint_library.filter('vehicle.*')
spawned_vehicles = []
random.shuffle(spawn_points) #A randomly ordered list of spawn points

for i in range(50):
    blueprint = random.choice(vehicle_blueprints)
    spawn_point = spawn_points[i]
    vehicle = world.try_spawn_actor(blueprint, spawn_point)
    if vehicle:
        spawned_vehicles.append(vehicle)
#print("Successfully generate {len(spawned_vehicles)} random vehicles")


#Generate ego vehicle
ego_bp = blueprint_library.find('vehicle.lincoln.mkz_2020')
ego_bp.set_attribute('role_name', 'hero')

for spawn_point in spawn_points:
    try:
        ego_vehicle = world.spawn_actor(ego_bp, spawn_point)
        if ego_vehicle:
            print("Generate successfully")
            break
    except:
        continue
spawned_vehicles.append(ego_vehicle)


# Animate vehicles under traffic rules
for vehicle in spawned_vehicles:
    vehicle.set_autopilot(True)

print("All vehicles have autonomous driving enabled")


#Get a csv file of vehicle status
SAMPLE_DT = 0.1          
DURATION  = 30.0        

#Get the status of the ego vehicle 
def get_state(ego):
    v = ego.get_velocity()
    ctrl = ego.get_control()
    speed = (v.x*v.x + v.y*v.y + v.z*v.z) ** 0.5   # m/s
    rpm = 700.0 + (abs(v.x) + abs(v.y)) * 50.0
    return {
        "engine_rpm": float(rpm),
        "speed": float(speed),
        "throttle": float(ctrl.throttle),
        "brake": float(ctrl.brake),
        "gear": int(ctrl.gear),
    }

#Record the status of the ego vehicle per unit time into a csv file
def original_data():
    n_steps = int(DURATION / SAMPLE_DT) #collect how many messages
    t0 = time.time()
    with open("data.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "engine_rpm", "speed", "throttle", "brake", "gear"]) #titleline 
        for i in range(n_steps):
            s = get_state(ego_vehicle)
            now = time.time() - t0
            writer.writerow([
                f"{now:.1f}",
                f"{s['engine_rpm']:.2f}",
                f"{s['speed']:.2f}",
                f"{s['throttle']:.2f}",
                f"{s['brake']:.2f}",
                s['gear']
            ])
            #Collect 
            next_t = t0 + (i + 1) * SAMPLE_DT
            dt = next_t - time.time()
            if dt > 0:
                time.sleep(dt)

if __name__ == "__main__":
    original_data()
    #Destroy all the generated items
    try: ego_vehicle.set_autopilot(False)
    except: pass
    for v in spawned_vehicles:
        try: v.destroy()
        except: pass
    print("Destroyed all actors.")

















