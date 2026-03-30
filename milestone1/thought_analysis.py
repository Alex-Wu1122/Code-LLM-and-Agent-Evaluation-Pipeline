import os
import json

def find_step_entities(thoughtStr, entityList):
  outList = []
  for entity in entityList:
    if entity in thoughtStr:
      outList.append(entity)
  return outList

def find_relevance(model_name: str, instance_id: str):
  traj_file = f'../Trajectories/{model_name}/{instance_id}/{instance_id}.traj'

  entityList = []

  with open("./issue_entities.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    assert type(data) is dict
    entityList = data[model_name][instance_id]
    assert type(entityList) is list

  resultList = {}
  
  with open(traj_file, "r", encoding="utf-8") as f:
    data = json.load(f)
    for i, step in enumerate(data['trajectory']):
      assert(type(step) is dict)
      stepList = find_step_entities(step['thought'], entityList)
      resultList[str(i + 1)] = stepList
  
  return resultList

if __name__ == '__main__':
  deepseek = {}
  for instanceName in os.listdir('../Trajectories/deepseek-v3'):
    deepseek[instanceName] = find_relevance('deepseek-v3', instanceName)

  gpt = {}
  for instanceName in os.listdir('../Trajectories/gpt-5-mini'):
    gpt[instanceName] = find_relevance('gpt-5-mini', instanceName)

  result = {}
  result['gpt-5-mini'] = gpt
  result['deepseek-v3'] = deepseek

  with open("thought_entity_relevance.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
