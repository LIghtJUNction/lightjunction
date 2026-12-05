using System.Diagnostics;
using System.Runtime.InteropServices;

var system = OperatingSystem.IsLinux() ? "linux"
    : OperatingSystem.IsMacOS() ? "osx"
    : OperatingSystem.IsWindows() ? "win" : null;
var cpu = RuntimeInformation.OSArchitecture switch
{
    Architecture.X64 => "x64",
    Architecture.Arm64 => "arm64",
    _ => null,
};
if (system is null || cpu is null)
{
    Console.Error.WriteLine("error: lightjunction is unavailable for this operating system or CPU");
    return 1;
}

var filename = OperatingSystem.IsWindows() ? "lightjunction.exe" : "lightjunction";
var binary = Path.Combine(AppContext.BaseDirectory, "binaries", $"{system}-{cpu}", filename);
try
{
    if (!OperatingSystem.IsWindows())
    {
        var mode = File.GetUnixFileMode(binary);
        if ((mode & UnixFileMode.UserExecute) == 0)
        {
            File.SetUnixFileMode(binary, mode | UnixFileMode.UserExecute);
        }
    }
    var start = new ProcessStartInfo(binary) { UseShellExecute = false };
    foreach (var argument in args)
    {
        start.ArgumentList.Add(argument);
    }
    using var child = Process.Start(start) ?? throw new InvalidOperationException("No child process");
    child.WaitForExit();
    return child.ExitCode;
}
catch (Exception error) when (error is IOException or UnauthorizedAccessException
    or System.ComponentModel.Win32Exception or InvalidOperationException)
{
    Console.Error.WriteLine($"error: Could not run lightjunction: {error.Message}");
    return 1;
}
