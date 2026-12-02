using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Lab01.AI
{
    public class DemoNavigation : MonoBehaviour
    {
        private NavMeshDataInstance instance;

        private void Awake()
        {
            var sources = new List<NavMeshBuildSource>();
            foreach (var box in FindObjectsByType<BoxCollider>(FindObjectsSortMode.None))
            {
                if (!box.enabled || box.isTrigger) continue;
                sources.Add(new NavMeshBuildSource
                {
                    shape = NavMeshBuildSourceShape.Box,
                    transform = box.transform.localToWorldMatrix * Matrix4x4.Translate(box.center),
                    size = box.size,
                });
            }

            var bounds = new Bounds(Vector3.up * 2f, new Vector3(24f, 8f, 24f));
            var data = NavMeshBuilder.BuildNavMeshData(
                NavMesh.GetSettingsByID(0), sources, bounds, Vector3.zero, Quaternion.identity);
            if (!data) return;

            instance = NavMesh.AddNavMeshData(data);
            foreach (var agent in FindObjectsByType<NavMeshAgent>(FindObjectsSortMode.None))
            {
                var feet = agent.transform.position - Vector3.up * agent.baseOffset;
                if (!NavMesh.SamplePosition(feet, out var hit, 2f, agent.areaMask)) continue;
                agent.transform.position = hit.position + Vector3.up * agent.baseOffset;
                agent.enabled = true;
            }
        }

        private void OnDestroy()
        {
            if (instance.valid) instance.Remove();
        }
    }
}
