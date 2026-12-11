package com.makar.gunun.client.renderer;

import com.makar.gunun.item.Glock17Item;
import software.bernie.geckolib.renderer.GeoItemRenderer;

public class Glock17Renderer extends GeoItemRenderer<Glock17Item> {
    public Glock17Renderer() {
        super(new Glock17Model());
    }
}
