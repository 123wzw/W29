import asyncio
import websockets
import json
import random
from dataclasses import dataclass
from typing import List, Optional, Dict
import threading
import time

@dataclass
class Car:
    id: int
    position: int
    velocity: int
    max_velocity: int
    color: str
    direction: str
    lane: int

class RoadSegment:
    def __init__(self, length: int, direction: str, lane: int, start_pos: tuple, end_pos: tuple):
        self.length = length
        self.direction = direction
        self.lane = lane
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.cars: List[Optional[Car]] = [None] * length

class Intersection:
    def __init__(self):
        self.road_length = 40
        self.intersection_size = 4
        
        self.roads = {
            'east': RoadSegment(self.road_length, 'east', 0, (0, 0), (self.road_length, 0)),
            'west': RoadSegment(self.road_length, 'west', 0, (0, 0), (-self.road_length, 0)),
            'north': RoadSegment(self.road_length, 'north', 0, (0, 0), (0, self.road_length)),
            'south': RoadSegment(self.road_length, 'south', 0, (0, 0), (0, -self.road_length)),
        }
        
        self.traffic_light_state = 'east_west'
        self.traffic_light_timer = 0
        self.traffic_light_duration = 30
        self.yellow_duration = 5
        
        self.car_id_counter = 0
        self.spawn_rate = 0.4
        self.max_velocity = 5
        self.slowdown_prob = 0.3
        
        self.colors = [
            '#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
            '#1abc9c', '#e67e22', '#34495e', '#95a5a6', '#d35400'
        ]
        
        self.locks = {
            'east': threading.Lock(),
            'west': threading.Lock(),
            'north': threading.Lock(),
            'south': threading.Lock(),
        }

    def get_light_state(self, direction: str) -> str:
        if self.traffic_light_timer < self.yellow_duration:
            return 'yellow'
        
        if direction in ['east', 'west']:
            return 'green' if self.traffic_light_state == 'east_west' else 'red'
        else:
            return 'green' if self.traffic_light_state == 'north_south' else 'red'

    def spawn_car(self, road_key: str):
        road = self.roads[road_key]
        
        if road.cars[0] is None and random.random() < self.spawn_rate:
            color = random.choice(self.colors)
            car = Car(
                id=self.car_id_counter,
                position=0,
                velocity=0,
                max_velocity=self.max_velocity,
                color=color,
                direction=road_key,
                lane=0
            )
            road.cars[0] = car
            self.car_id_counter += 1

    def update_traffic_lights(self):
        self.traffic_light_timer += 1
        if self.traffic_light_timer >= self.traffic_light_duration:
            self.traffic_light_timer = 0
            self.traffic_light_state = 'north_south' if self.traffic_light_state == 'east_west' else 'east_west'

    def nasch_step(self, road: RoadSegment, road_key: str):
        cars = road.cars
        length = len(cars)
        
        light_state = self.get_light_state(road_key)
        intersection_start = self.road_length // 2 - self.intersection_size // 2
        intersection_end = self.road_length // 2 + self.intersection_size // 2
        
        positions_to_update = []
        for i in range(length):
            if cars[i] is not None:
                positions_to_update.append(i)
        
        for pos in sorted(positions_to_update, reverse=True):
            car = cars[pos]
            if car is None:
                continue
            
            if car.velocity < car.max_velocity:
                car.velocity += 1
            
            distance = 0
            next_pos = pos + 1
            while next_pos < length and cars[next_pos] is None:
                distance += 1
                next_pos += 1
            
            if light_state in ['red', 'yellow']:
                if pos < intersection_start and intersection_start - pos <= car.velocity:
                    if light_state == 'red' or (light_state == 'yellow' and self.traffic_light_timer > self.yellow_duration):
                        car.velocity = min(car.velocity, max(0, intersection_start - pos - 1))
            
            if distance < car.velocity:
                car.velocity = max(0, distance)
            
            if car.velocity > 0 and random.random() < getattr(self, 'slowdown_prob', 0.3):
                car.velocity -= 1
            
            new_pos = pos + car.velocity
            if new_pos >= length:
                cars[pos] = None
            else:
                cars[pos] = None
                cars[new_pos] = car

    def step(self):
        for road_key in ['east', 'west', 'north', 'south']:
            self.spawn_car(road_key)
        
        for road_key, road in self.roads.items():
            self.nasch_step(road, road_key)
        
        self.update_traffic_lights()

    def get_state(self) -> Dict:
        cars_data = []
        
        for road_key, road in self.roads.items():
            for pos, car in enumerate(road.cars):
                if car is not None:
                    x, z = self.position_to_world(pos, road_key)
                    cars_data.append({
                        'id': car.id,
                        'x': x,
                        'z': z,
                        'color': car.color,
                        'direction': car.direction,
                        'velocity': car.velocity
                    })
        
        return {
            'cars': cars_data,
            'traffic_lights': {
                'east_west': self.get_light_state('east'),
                'north_south': self.get_light_state('north')
            },
            'time': time.time()
        }

    def get_params(self) -> Dict:
        return {
            'max_velocity': self.max_velocity,
            'spawn_rate': self.spawn_rate,
            'slowdown_prob': 0.3,
            'traffic_light_duration': self.traffic_light_duration,
            'yellow_duration': self.yellow_duration
        }

    def set_params(self, params: Dict) -> Dict:
        if 'max_velocity' in params:
            self.max_velocity = max(1, min(10, int(params['max_velocity'])))
            for road in self.roads.values():
                for car in road.cars:
                    if car:
                        car.max_velocity = self.max_velocity
        
        if 'spawn_rate' in params:
            self.spawn_rate = max(0.0, min(1.0, float(params['spawn_rate'])))
        
        if 'slowdown_prob' in params:
            self.slowdown_prob = max(0.0, min(1.0, float(params['slowdown_prob'])))
        
        if 'traffic_light_duration' in params:
            self.traffic_light_duration = max(10, min(120, int(params['traffic_light_duration'])))
        
        if 'yellow_duration' in params:
            self.yellow_duration = max(1, min(10, int(params['yellow_duration'])))
        
        return self.get_params()

    def position_to_world(self, pos: int, direction: str) -> tuple:
        center_offset = self.road_length // 2
        road_width = 2
        
        if direction == 'east':
            return (pos - center_offset, road_width)
        elif direction == 'west':
            return (center_offset - pos, -road_width)
        elif direction == 'north':
            return (road_width, pos - center_offset)
        else:
            return (-road_width, center_offset - pos)

class SimulationServer:
    def __init__(self, host: str = 'localhost', port: int = 8765):
        self.host = host
        self.port = port
        self.intersection = Intersection()
        self.clients = set()
        self.running = True

    async def handle_client(self, websocket):
        self.clients.add(websocket)
        print(f"Client connected. Total clients: {len(self.clients)}")
        
        try:
            params = self.intersection.get_params()
            await websocket.send(json.dumps({
                'type': 'params',
                **params
            }))
            
            async for message in websocket:
                data = json.loads(message)
                if data.get('action') == 'get_state':
                    state = self.intersection.get_state()
                    await websocket.send(json.dumps(state))
                elif data.get('action') == 'reset':
                    self.intersection = Intersection()
                    params = self.intersection.get_params()
                    await websocket.send(json.dumps({
                        'type': 'params',
                        **params
                    }))
                elif data.get('action') == 'get_params':
                    params = self.intersection.get_params()
                    await websocket.send(json.dumps({
                        'type': 'params',
                        **params
                    }))
                elif data.get('action') == 'set_params':
                    new_params = data.get('params', {})
                    updated = self.intersection.set_params(new_params)
                    response = {
                        'type': 'params_updated',
                        **updated
                    }
                    await websocket.send(json.dumps(response))
                    await asyncio.gather(
                        *[client.send(json.dumps({'type': 'params', **updated})) 
                          for client in self.clients if client != websocket],
                        return_exceptions=True
                    )
        except websockets.exceptions.ConnectionClosed:
            print("Client disconnected")
        finally:
            self.clients.remove(websocket)
            print(f"Client removed. Total clients: {len(self.clients)}")

    async def broadcast_state(self):
        while self.running:
            self.intersection.step()
            state = self.intersection.get_state()
            
            if self.clients:
                await asyncio.gather(
                    *[client.send(json.dumps(state)) for client in self.clients],
                    return_exceptions=True
                )
            
            await asyncio.sleep(0.1)

    async def start(self):
        server = await websockets.serve(self.handle_client, self.host, self.port)
        print(f"WebSocket server started on ws://{self.host}:{self.port}")
        
        broadcast_task = asyncio.create_task(self.broadcast_state())
        
        await server.wait_closed()
        self.running = False
        await broadcast_task

if __name__ == "__main__":
    server = SimulationServer()
    asyncio.run(server.start())
