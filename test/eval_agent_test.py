import logging 
from test_projects_data import get_project
import sys
import time
from eval_agent import EvalAgent

project_id = sys.argv[1]
code_sections = sys.argv[2].split(",")

logging.basicConfig(
    filename=f'logs/agent_{time.strftime("%Y%m%d_%H%M%S")}.log', 
    filemode='w',
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

project = get_project(project_id)
agent = EvalAgent(project)

logging.info(f"Evaluating project {project_id} with code sections: {code_sections}")

template = Template(type="test", template={
                                           })

result = agent.evaluate_template(template, num_retries=1)

logging.info(f"Evaluation results: {result}")
print(f"Evaluation results: {result}")
