package com.makar.gunun.registry;

import com.makar.gunun.Gunun;
import com.makar.gunun.item.Glock17Item;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, Gunun.MOD_ID);

    public static final RegistryObject<Item> GLOCK_17 = ITEMS.register(
            "glock_17",
            () -> new Glock17Item(new Item.Properties().stacksTo(1))
    );

    public static final RegistryObject<Item> NINE_MM_ROUND = ITEMS.register(
            "nine_mm_round",
            () -> new Item(new Item.Properties())
    );

    private ModItems() {
    }
}
