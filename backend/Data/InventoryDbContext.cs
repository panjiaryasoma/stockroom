using Microsoft.EntityFrameworkCore;
using Stockroom.Models;

namespace Stockroom.Data;

public sealed class InventoryDbContext(DbContextOptions<InventoryDbContext> options) : DbContext(options)
{
    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        var product = modelBuilder.Entity<Product>();
        product.ToTable("Products");
        product.HasKey(p => p.Id);
        product.Property(p => p.Code).IsRequired().HasMaxLength(20);
        product.Property(p => p.Name).IsRequired().HasMaxLength(100);
        product.HasIndex(p => p.Code).IsUnique();
    }
}
