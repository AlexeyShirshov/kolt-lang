namespace CompilerPerfStep10;

public static class SumSquares
{
    public static int SumSquaresValue(int n)
    {
        var values = new int[n];
        var i = 0;
        var total = 0;
        while (i < values.Length)
        {
            values[i] = i * i;
            total = total + values[i];
            i = i + 1;
        }
        return total;
    }
}
