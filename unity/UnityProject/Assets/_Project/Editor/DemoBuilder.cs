using Lab01.AI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.SceneManagement;

namespace Lab01.Editor
{
 public static class DemoBuilder
 {
  [MenuItem("GameAI/Lab01/Create Demo Scene")]
  public static void Create()
  {
   Scene s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
   System.IO.Directory.CreateDirectory("Assets/_Project/Scenes");
   var nav=new GameObject("Runtime NavMesh");nav.AddComponent<DemoNavigation>();nav.AddComponent<DemoUI>();
   Cube("Ground",new Vector3(0,-.25f,0),new Vector3(20,.5f,20),new Color(.22f,.28f,.25f));
   Cube("Wall North",new Vector3(0,1,10),new Vector3(20,2,.5f),Color.gray);Cube("Wall South",new Vector3(0,1,-10),new Vector3(20,2,.5f),Color.gray);Cube("Wall East",new Vector3(10,1,0),new Vector3(.5f,2,20),Color.gray);Cube("Wall West",new Vector3(-10,1,0),new Vector3(.5f,2,20),Color.gray);
   Cube("Obstacle A",new Vector3(-3,1,1),new Vector3(3,2,1),new Color(.32f,.38f,.44f));Cube("Obstacle B",new Vector3(3,1,-2),new Vector3(1,2,4),new Color(.32f,.38f,.44f));Cube("Obstacle C",new Vector3(1,1,4),new Vector3(4,2,1),new Color(.32f,.38f,.44f));
   var patrol=new Transform[4];Vector3[] pts={new(-7,0,-7),new(7,0,-7),new(7,0,7),new(-7,0,7)};for(int i=0;i<4;i++){var p=GameObject.CreatePrimitive(PrimitiveType.Sphere);p.name="Waypoint "+(i+1);p.transform.position=pts[i];p.transform.localScale=Vector3.one*.45f;p.GetComponent<Collider>().enabled=false;p.GetComponent<Renderer>().sharedMaterial=Mat(Color.yellow);patrol[i]=p.transform;}
   var player=Capsule("Player",new Vector3(-7,1,0),Color.cyan);player.AddComponent<PlayerMover>();
   var guard=Capsule("Guard",new Vector3(-7,1,-7),Color.red);var agent=guard.AddComponent<NavMeshAgent>();agent.enabled=false;agent.baseOffset=1;agent.speed=3;agent.angularSpeed=240;agent.acceleration=12;var brain=guard.AddComponent<GuardBrain>();brain.Player=player.transform;brain.Waypoints=patrol;brain.Obstacles=~0;
   var cam=new GameObject("Main Camera").AddComponent<Camera>();cam.tag="MainCamera";cam.transform.position=new Vector3(0,19,-17);cam.transform.rotation=Quaternion.Euler(48,0,0);cam.fieldOfView=55;new GameObject("Directional Light").AddComponent<Light>().type=LightType.Directional;
   EditorSceneManager.SaveScene(s,"Assets/_Project/Scenes/Lab01Demo.unity");EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene("Assets/_Project/Scenes/Lab01Demo.unity",true)};AssetDatabase.SaveAssets();
  }
  static GameObject Cube(string n,Vector3 p,Vector3 z,Color c){var o=GameObject.CreatePrimitive(PrimitiveType.Cube);o.name=n;o.transform.position=p;o.transform.localScale=z;o.GetComponent<Renderer>().sharedMaterial=Mat(c);return o;}
  static GameObject Capsule(string n,Vector3 p,Color c){var o=GameObject.CreatePrimitive(PrimitiveType.Capsule);o.name=n;o.transform.position=p;o.GetComponent<Renderer>().sharedMaterial=Mat(c);return o;}
  static Material Mat(Color c){var m=new Material(Shader.Find("Universal Render Pipeline/Lit")??Shader.Find("Standard"));m.color=c;return m;}
 }
}
