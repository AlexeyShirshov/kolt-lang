using System.Threading.Tasks;

namespace InteropProbe
{
    /// <summary>
    /// Isolated CLR fixture for the Step 24 compiler-boundary diagnostic (#105).
    /// Actual declaration under test: Reader.ReadAsync(): Task&lt;int&gt;.
    /// Deterministic completed task (35); controllable completion, pending/failure
    /// paths and cross-thread resumption are later #105 work and are not claimed here.
    /// </summary>
    public static class Reader
    {
        public static Task<int> ReadAsync()
        {
            return Task.FromResult(35);
        }
    }
}
