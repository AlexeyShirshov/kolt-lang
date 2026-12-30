namespace CompilerPerfStep10;

public static class Fib
{
    public static int FibValue(int n)
    {
        if (n < 2)
        {
            return n;
        }
        return FibValue(n - 1) + FibValue(n - 2);
    }
}
