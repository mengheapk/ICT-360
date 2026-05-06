# Lab 4 - Group 5

## Objective

This lab is about designing and implementing a multi-sensor IoT monitoring system using ESP32 and MicroPython, consisting of MLX90614 (body temperature), MQ-5 (gas sensor), BMP280 (room temperature, pressure, altitude), and DS3231 (RTC).

## Task 1 - Gas Filtering (Moving Average)

Read MQ-5 using ESP32 ADC (12-bit [range is from 0 to 4095] ), store the last 5 readings, compute the moving average, print raw and averaged value, and send the averaged value to Node-RED.

Evidence:
* THONNY:

![Evidence](assets/task1.png)

* NODE-RED:

![Evidence](assets/task1.1.png)

## Task 2 - Gas Risk Classification

The system categorizes environmental safety based on gas concentration levels.

| Gas Concentration (Unit) | Risk Level |
|-------|----------|
| ≤ 2100| SAFE |
| 2100 - 2599| WARNING |
| ≥ 2600 | DANGER |

Evidence:
We were not able to demonstrate the different risk states due to limited gas concentration in the environment, but below is the code we used to implement the logic:

```python
def classify_gas(avg):
    if avg < 2100:
        return "SAFE"
    elif avg < 2600:
        return "WARNING"
    else:
        return "DANGER"
```

## Task 3 - Fever Detection Logic

The system includes an automated screening layer to identify potential health risks based on body temperature.

Classification Criteria:

* If the recorded temperature is greater than or equal to 32.5 celcius, the system triggers a positive flag ( body_temp ≥ 32.5°C → fever_flag = 1). 

* If the temperature is below 32.5 celcius, the system remains in a neutral state (Else → fever_flag = 0).

Evidence:
* THONNY:

![Evidence](assets/task3.png)

* NODE-RED:

![Evidence](assets/task3.1.png)

Notice: In the evidence when the body_temp is above 32.5°C (e.g. 32.59°C, 34.25°C, 32.59°C, and 33.77°C), the fever_flag is set to 1, otherwise it remains 0.

Evidence of Video Demonstration: [IOT | Task 3: Fever Detection Logic](https://youtu.be/lZ3kfA9jRRw)

## Task 4 - Pressure & Altitude Monitoring (Grafana)

We implemented the Grafana dashboard in this task, including  the Gas Average, Risk Level Display, Body Temperature Gauge, Pressure Graph, Altitude Graph, pressure from BMP280, altitude (meters), DS3231 timestamp.

Evidence:

![Evidence](assets/task4.png)

| Required Equipment|
|-----------------|
| ESP32 Dev Board|
| MLX90614 Infrared Temperature Sensor |
| MQ-5 Gas Sensor|
| BMP280 Sensor |
| DS3231 RTC |
| Jumper wires |
| USB cable + Laptop with Thonny |
| Node-red |
| Influxdb |
| Grafana |
| Wi-Fi |

Hardware configuration: The system uses the MLX90614, BMP280, and DS3231 sensors connected through the I2C protocol using SDA (GPIO21) and SCL (GPIO22) to provide body temperature, pressure, altitude, and timestamp data. For gas detection, the MQ-5 sensor is connected to GPIO34, where its analog signal is read by the ESP32 ADC and converted into a digital value. These sensors work together to collect environmental and body-related data. The ESP32 then uses its built-in Wi-Fi to publish the processed data to the HiveMQ MQTT broker every 2 seconds for cloud monitoring and visualization.

## Wiring Photo

![Evidence](assets/Wiring_Photo_Lab4.JPG)

## Flowchart

This is the flow of the program that monitors gas levels and body temperature, then transmits the collected sensor data wirelessly. 

![Evidence](assets/Lab4-2.png)

This flowchart describes what happens to that JSON packet, including the node-re4d, influxdb, and grafana stack.

![Evidence](assets/flowchart-2.png)

## Node-RED flow export file

[View Node-RED flow export file](assets/node-red.json)

## InfluxDB

Below is a sample of the data stored in our database (InfluxDB):

![Evidence](assets/influxdb.png)

## Grafana dashboard

![Evidence](assets/task4.png)

## Short demo video

Evidence of Video Demonstration for Lab4: [IOT | LAB 4: Multi-Sensor IoT Monitoring with Grafana Dashboard](https://youtu.be/qgkaG-fai6o)