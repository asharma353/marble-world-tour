using UnityEngine;

public class ClickToSwitchWorld : MonoBehaviour
{
    public GameObject world1Root;
    public GameObject world2Root;
    public GameObject world3Root;
    public GameObject world4Root;
    public GameObject world5Root;

    public Transform spawnInWorld2;
    public Transform spawnInWorld3;
    public Transform spawnInWorld4;
    public Transform spawnInWorld5;

    [Tooltip("Which world to transition to when this object is clicked (2-5).")]
    public int targetWorld = 2;

    [Tooltip("If set, moves this instead of Camera.main (e.g. FPS player root).")]
    public Transform viewerRoot;

    private void OnMouseDown()
    {
        // Deactivate all worlds
        SetWorldActive(world1Root, false);
        SetWorldActive(world2Root, false);
        SetWorldActive(world3Root, false);
        SetWorldActive(world4Root, false);
        SetWorldActive(world5Root, false);

        // Activate the target world and get its spawn point
        GameObject targetWorldRoot = null;
        Transform spawnPoint = null;

        switch (targetWorld)
        {
            case 2:
                targetWorldRoot = world2Root;
                spawnPoint = spawnInWorld2;
                break;
            case 3:
                targetWorldRoot = world3Root;
                spawnPoint = spawnInWorld3;
                break;
            case 4:
                targetWorldRoot = world4Root;
                spawnPoint = spawnInWorld4;
                break;
            case 5:
                targetWorldRoot = world5Root;
                spawnPoint = spawnInWorld5;
                break;
            default:
                Debug.LogWarning($"Invalid targetWorld: {targetWorld}. Must be 2-5.");
                return;
        }

        SetWorldActive(targetWorldRoot, true);

        if (spawnPoint == null)
            return;

        var viewer = viewerRoot != null
            ? viewerRoot
            : Camera.main != null
                ? Camera.main.transform
                : null;

        if (viewer == null)
            return;

        viewer.position = spawnPoint.position;
        viewer.rotation = spawnPoint.rotation;
    }

    private void SetWorldActive(GameObject world, bool active)
    {
        if (world != null)
            world.SetActive(active);
    }
}
