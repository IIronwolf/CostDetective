
import json
from kubernetes import client


def probe_kubernetes():
    # Create a sample Kubernetes Node.
    node = client.V1Node(
        metadata=client.V1ObjectMeta(name="worker-node-1"),
        status=client.V1NodeStatus(
            capacity={
                "cpu": "4",
                "memory": "16Gi",
            },
            conditions=[
                client.V1NodeCondition(
                    type="Ready",
                    status="True",
                )
            ],
        ),
    )

    # Create a sample Kubernetes Deployment.
    deployment = client.V1Deployment(
        metadata=client.V1ObjectMeta(name="api-gateway"),
        spec=client.V1DeploymentSpec(
            replicas=6,
            selector=client.V1LabelSelector(
                match_labels={"app": "api-gateway"}
            ),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(
                    labels={"app": "api-gateway"}
                ),
                spec=client.V1PodSpec(
                    containers=[
                        client.V1Container(
                            name="api-gateway",
                            image="nginx:latest",
                        )
                    ]
                ),
            ),
        ),
        status=client.V1DeploymentStatus(
            replicas=6,
            ready_replicas=6,
        ),
    )

    # Convert Kubernetes Python objects into JSON-compatible dictionaries.
    api_client = client.ApiClient()

    response = {
        "nodes": api_client.sanitize_for_serialization(node),
        "deployments": api_client.sanitize_for_serialization(deployment),
    }

    # Verify the required Kubernetes fields.
    assert response["nodes"]["status"]["capacity"]["cpu"] == "4"
    assert response["nodes"]["status"]["capacity"]["memory"] == "16Gi"

    assert any(
        condition["type"] == "Ready" and condition["status"] == "True"
        for condition in response["nodes"]["status"]["conditions"]
    )

    assert response["deployments"]["spec"]["replicas"] == 6
    assert response["deployments"]["status"]["readyReplicas"] == 6

    print("Kubernetes schema verification passed!")

    # Save the response.
    output_path = "experiments/raw_k8s_response.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(response, file, indent=2)

    print(f"Kubernetes response saved to {output_path}")
    print(json.dumps(response, indent=2))


if __name__ == "__main__":
    probe_kubernetes()
