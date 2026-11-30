import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ActifComponent } from './actif';

describe('ActifComponent', () => {
    let component: ActifComponent;
    let fixture: ComponentFixture<ActifComponent>;

    beforeEach(async () => {
        await TestBed.configureTestingModule({
            imports: [ActifComponent]
        }).compileComponents();

        fixture = TestBed.createComponent(ActifComponent);
        component = fixture.componentInstance;
        await fixture.whenStable();
    });

    it('should create', () => {
        expect(component).toBeTruthy();
    });
});
