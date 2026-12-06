// HO-10. Esqueleto para Arduino Nano 33 BLE Sense + biblioteca TFLite Micro.
// No validado ni medido en placa física. Requiere adaptar includes a la distribución instalada.
#include <TensorFlowLite.h>
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "model_data.h"
#include "normalizacion.h"

alignas(16) uint8_t arena[16 * 1024]; // Estimación inicial; medir AllocateTensors en la placa.
tflite::MicroInterpreter* interpreter;
float raw[4] = {35,12,2,3}; // Ejemplo sintético; nunca dato biométrico.

void setup() {
  Serial.begin(115200);
  const tflite::Model* model=tflite::GetModel(g_model);
  if(model->version()!=TFLITE_SCHEMA_VERSION) { Serial.println("Schema incompatible"); return; }
  static tflite::MicroMutableOpResolver<2> resolver;
  resolver.AddFullyConnected();
  resolver.AddRelu();
  static tflite::MicroInterpreter instance(model,resolver,arena,sizeof(arena));
  interpreter=&instance;
  if(interpreter->AllocateTensors()!=kTfLiteOk) {
    Serial.println("Arena insuficiente u operador incompatible"); interpreter=nullptr; return;
  }
  TfLiteTensor* input=interpreter->input(0);
  for(int i=0;i<4;i++){
    float normalized=(raw[i]-FEATURE_MEAN[i])/FEATURE_STD[i];
    int value=lround(normalized/input->params.scale)+input->params.zero_point;
    input->data.int8[i]=(int8_t)constrain(value,-128,127);
  }
  unsigned long started=micros();
  if(interpreter->Invoke()!=kTfLiteOk){Serial.println("Error de inferencia");return;}
  unsigned long elapsed=micros()-started;
  TfLiteTensor* output=interpreter->output(0);
  float result=(output->data.int8[0]-output->params.zero_point)*output->params.scale;
  Serial.print("Dias estimados (demo): ");Serial.println(result);
  Serial.print("Latencia us: ");Serial.println(elapsed);
}
void loop() {}
